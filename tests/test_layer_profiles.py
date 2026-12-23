import copy

import pytest

from laser_aligner.materials.layer_profiles import LayerProfileStore, load_profile_command
from laser_aligner.project import CommandStack, OperationLayer, ProjectDocument, SceneObject
from laser_aligner.project.model import LayerMode, LayerOutputChangeError

SCOPE = ("machine", "tool")


def profile(*layers):
    return {"scope": list(SCOPE), "layers": [layer.to_dict() for layer in layers]}


def test_profile_library_round_trip_and_delete(tmp_path):
    store = LayerProfileStore(tmp_path / "profiles.json")
    layers = [OperationLayer(power_percent=17, passes=3, air_assist=True)]
    store.save("Paper", SCOPE, layers)
    assert LayerProfileStore(store.path).read()["Paper"] == profile(*layers)
    with pytest.raises(ValueError, match="already exists"):
        store.save("Paper", SCOPE, layers)
    store.delete("Paper")
    assert store.read() == {}


def test_invalid_library_is_not_overwritten(tmp_path):
    store = LayerProfileStore(tmp_path / "profiles.json")
    store.path.write_text('{"schema_version": 999}', encoding="utf-8")
    original = store.path.read_bytes()
    with pytest.raises(ValueError):
        store.save("Paper", SCOPE, [OperationLayer()])
    assert store.path.read_bytes() == original


def test_load_remaps_by_color_and_undo_restores_objects_and_layers():
    old = OperationLayer(color="#123456", power_percent=10)
    obj = SceneObject.rectangle(old.id)
    document = ProjectDocument(layers=[old], objects=[obj])
    saved = OperationLayer(color=old.color, power_percent=45, output_enabled=False)
    extra = OperationLayer(color="#ABCDEF", passes=4)
    with pytest.raises(LayerOutputChangeError, match="increase power"):
        load_profile_command(document, profile(saved, extra), SCOPE)
    command = load_profile_command(document, profile(saved, extra), SCOPE, confirm_output_change=True)
    command.redo()
    assert [layer.to_dict() for layer in document.layers] == [
        saved.to_dict(), extra.to_dict(),
    ]
    assert obj.layer_id == saved.id
    assert document.revision == 1
    document.validate()
    command.undo()
    assert document.layers[0].to_dict() == old.to_dict()
    assert obj.layer_id == old.id
    command.redo()
    assert obj.layer_id == saved.id
    document.validate()


@pytest.mark.parametrize("failure", ["missing", "ambiguous", "scope", "power", "empty"])
def test_load_rejects_invalid_profile_without_changing_project(failure):
    current = OperationLayer(color="#123456")
    document = ProjectDocument(
        layers=[current], objects=[SceneObject.rectangle(current.id)],
    )
    raw = profile(OperationLayer(color=current.color))
    if failure == "missing":
        raw["layers"][0]["color"] = "#ABCDEF"
    elif failure == "ambiguous":
        raw["layers"].append(OperationLayer(color=current.color).to_dict())
    elif failure == "scope":
        raw["scope"] = ["another-machine", "tool"]
    elif failure == "power":
        raw["layers"][0]["power_percent"] = 101
    else:
        raw["layers"] = []
    before = copy.deepcopy(document.to_dict())
    with pytest.raises(ValueError):
        load_profile_command(document, raw, SCOPE)
    assert document.to_dict() == before


def test_same_layer_identity_survives_color_change():
    layer = OperationLayer()
    document = ProjectDocument(layers=[layer], objects=[SceneObject.rectangle(layer.id)])
    raw = profile(layer)
    raw["layers"][0]["color"] = "#123456"
    load_profile_command(document, raw, SCOPE).redo()
    assert document.objects[0].layer_id == layer.id
    assert document.layers[0].color == "#123456"


def test_profile_operation_change_on_same_layer_needs_review():
    layer = OperationLayer(name="Engrave", mode=LayerMode.FILL, power_percent=40, vector_power_correction=20)
    doc = ProjectDocument(layers=[layer], objects=[SceneObject.rectangle(layer.id)])
    replacement = profile(layer)
    replacement["layers"][0]["mode"] = "line"
    before = doc.to_dict()
    with pytest.raises(LayerOutputChangeError, match="Fill.*Line.*operation type"):
        load_profile_command(doc, replacement, SCOPE)
    assert doc.to_dict() == before
    command = load_profile_command(doc, replacement, SCOPE, confirm_output_change=True)
    command.redo()
    assert doc.get_layer(layer.id).mode == LayerMode.LINE
    command.undo()
    assert doc.get_layer(layer.id).mode == LayerMode.FILL


def test_load_rejects_merging_two_used_layers():
    layers = [OperationLayer(color="#123456"), OperationLayer(color="#123456")]
    document = ProjectDocument(
        layers=layers, objects=[SceneObject.rectangle(layer.id) for layer in layers],
    )
    with pytest.raises(ValueError, match="combine"):
        load_profile_command(document, profile(OperationLayer(color="#123456")), SCOPE)


def test_failed_publication_preserves_saved_library(tmp_path, monkeypatch):
    store = LayerProfileStore(tmp_path / "profiles.json")
    store.save("Original", SCOPE, [OperationLayer()])
    before = store.path.read_bytes()

    def fail_replace(*args):
        raise OSError("Simulated publication failure")

    monkeypatch.setattr("laser_aligner.storage.os.replace", fail_replace)
    with pytest.raises(OSError):
        store.save("New", SCOPE, [OperationLayer()])
    assert store.path.read_bytes() == before


def test_loaded_settings_are_independent_of_library_payload():
    document = ProjectDocument.new()
    raw = profile(OperationLayer(power_percent=20))
    command = load_profile_command(document, raw, SCOPE)
    raw["layers"][0]["power_percent"] = 99
    command.redo()
    assert document.layers[0].power_percent == 20
    command.undo()
    command.redo()
    assert document.layers[0].power_percent == 20


def test_overwrite_replaces_whole_set_preserving_other_profiles(tmp_path):
    store = LayerProfileStore(tmp_path / "profiles.json")
    store.save("Paper", SCOPE, [OperationLayer()])
    store.save("Other", SCOPE, [OperationLayer()])
    other = store.read()["Other"]
    replacement = [OperationLayer(power_percent=23, passes=3), OperationLayer()]
    store.save("Paper", SCOPE, replacement, overwrite=True)
    assert store.read()["Paper"] == profile(*replacement)
    assert store.read()["Other"] == other


@pytest.mark.parametrize("failure", ["missing", "scope", "invalid", "publication"])
def test_overwrite_rejection_preserves_library(tmp_path, monkeypatch, failure):
    store = LayerProfileStore(tmp_path / "profiles.json")
    store.save("Paper", SCOPE, [OperationLayer()])
    before = store.path.read_bytes()
    name = "Missing" if failure == "missing" else "Paper"
    scope = ("other", "tool") if failure == "scope" else SCOPE
    layers = [] if failure == "invalid" else [OperationLayer(power_percent=22)]
    if failure == "publication":
        def fail_replace(*args):
            raise OSError("Publication failed")
        monkeypatch.setattr("laser_aligner.storage.os.replace", fail_replace)
    with pytest.raises((ValueError, OSError)):
        store.save(name, scope, layers, overwrite=True)
    assert store.path.read_bytes() == before


@pytest.mark.parametrize("same_id", [False, True], ids=["color", "id"])
@pytest.mark.parametrize("source", [
    {"output_enabled": False, "power_percent": 0},
    {"visible": False, "power_percent": 85},
    {"power_percent": 0},
    {"power_percent": 30},
])
def test_loading_used_layer_requires_review_before_escalation(source, same_id):
    old = OperationLayer(name="Artwork", **source)
    shape = SceneObject.rectangle(old.id)
    document = ProjectDocument(layers=[old], objects=[shape])
    new = OperationLayer(name="Production", color=old.color, power_percent=85)
    if same_id:
        new.id = old.id
    raw = profile(new)
    before = document.to_dict()
    with pytest.raises(LayerOutputChangeError, match="Production.*85%"):
        load_profile_command(document, raw, SCOPE)
    assert document.to_dict() == before

    stack = CommandStack()
    command = load_profile_command(document, raw, SCOPE, confirm_output_change=True)
    stack.execute(command)
    assert document.visible_output_objects() == [shape]
    assert document.get_layer(shape.layer_id) == new
    assert stack.undo() and document.get_layer(shape.layer_id) == old
    assert stack.redo() and document.get_layer(shape.layer_id) == new
    assert stack.undo()
    document.layers[0].passes = 4
    before = document.to_dict()
    with pytest.raises(LayerOutputChangeError, match="changed"):
        stack.redo()
    assert document.to_dict() == before and stack.can_redo


def test_all_changed_operations_shown_and_approval_excludes_added_artwork():
    old = [OperationLayer(name=name, color=color, output_enabled=False)
           for name, color in (("A", "#AABBCC"), ("B", "#DDEEFF"))]
    document = ProjectDocument(layers=old, objects=[SceneObject.rectangle(layer.id) for layer in old])
    raw = profile(*(OperationLayer(name="Cut " + layer.name, color=layer.color) for layer in old))
    with pytest.raises(LayerOutputChangeError) as error:
        load_profile_command(document, raw, SCOPE)
    assert "Cut A" in str(error.value) and "Cut B" in str(error.value)
    command = load_profile_command(document, raw, SCOPE, confirm_output_change=True)
    document.add_object(SceneObject.ellipse(old[1].id))
    before = document.to_dict()
    with pytest.raises(LayerOutputChangeError, match="changed"):
        command.redo()
    assert document.to_dict() == before


def test_guide_only_profile_remains_inert_and_cannot_be_reused_after_promotion():
    old = OperationLayer(power_percent=0, output_enabled=False)
    guide = SceneObject.rectangle(old.id, is_sketch_guide=True)
    document = ProjectDocument(layers=[old], objects=[guide])
    command = load_profile_command(document, profile(OperationLayer(color=old.color, power_percent=85)), SCOPE)
    command.redo()
    assert not document.visible_output_objects() and guide.is_sketch_guide
    command.undo()
    guide.is_sketch_guide = False
    with pytest.raises(LayerOutputChangeError, match="changed"):
        command.redo()
    assert guide.layer_id == old.id and not document.visible_output_objects()
