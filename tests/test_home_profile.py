import base64
import json
from dataclasses import asdict
from pathlib import Path

import pytest

from laser_aligner.calibration.profiles import CalibrationProfileSignature, signature_from_camera_settings
from laser_aligner.config import load_settings
from laser_aligner.first_run import build_hardware_config
from laser_aligner.home_profile import export_profile, optics, read_calibration, updated_profile, validate_profile
from laser_aligner.home_setup import install
from laser_aligner.machine.profiles import MachineRegistry

IP = "10.0.0.42"


def encoded(value):
    return base64.b64encode(json.dumps(value).encode()).decode()


def make_profile(tmp_path, ip=IP):
    config = build_hardware_config(
        Path("config/default.json"), host=ip, controller_port=8765, camera_port=8766,
        width_mm=220, height_mm=220, focus_value=10,
    )
    tmp_path.mkdir(exist_ok=True, parents=True)
    source = tmp_path / "example-config.json"
    source.write_text(json.dumps(config), encoding="utf-8")
    settings = load_settings(source)
    signature = signature_from_camera_settings(settings.camera)
    registry = MachineRegistry.load_or_migrate(settings, tmp_path / "example-registry.json")
    camera = config["camera"]
    points = [
        {"image_x": x, "image_y": y, "machine_x": x, "machine_y": y}
        for x, y in ((0, 0), (0, 220), (220, 220), (220, 0))
    ]
    identity = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    bed = {
        "image_to_machine": identity, "machine_to_image": identity,
        "image_width": 1920, "image_height": 1080, "rms_error_mm": 0,
        "max_error_mm": 0, "inlier_count": 4, "point_count": 4,
        "created_at": 12345, "points": points,
        "provenance": {
            "schema_version": 1,
            "lens_model_id": None,
            "camera": {key: camera[key] for key in ("width", "height", "controls", "device", "fourcc")},
            "work_area": asdict(settings.machine.work_area),
            "pixels_per_mm": settings.calibration.bed.pixels_per_mm,
        },
    }
    return {
        "config": config, "registry": json.loads(registry.path.read_bytes()), "token": "a" * 32,
        "calibration": {
            "profile.json": encoded(signature.to_dict()),
            "bed_calibration.json": encoded(bed),
            "bed_points.json": encoded(points),
        },
    }


def _write_source(root, profile, *, registry=True):
    for name in ("config", "secrets", "data"):
        (root / name).mkdir(parents=True)
    (root / "config/network-local.json").write_text(json.dumps(profile["config"]), encoding="utf-8")
    if registry:
        (root / "data/machines.json").write_text(json.dumps(profile["registry"]), encoding="utf-8")
    (root / "secrets/bridge-token.txt").write_text(profile["token"], encoding="utf-8")
    key = json.loads(base64.b64decode(profile["calibration"]["profile.json"]))["key"]
    directory = root / "data/calibration_profiles" / key
    directory.mkdir(parents=True)
    for name, value in profile["calibration"].items():
        target = directory / name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(base64.b64decode(value))
    return directory


@pytest.mark.parametrize("registry", [True, False])
def test_export_only_active_profile_preserves_source_even_when_migrating(tmp_path, registry):
    profile = make_profile(tmp_path)
    root = tmp_path / "original"
    if registry:
        active = profile["registry"]["machines"][0]
        other = {**active, "id": "unrelated", "name": "private unrelated name"}
        profile["registry"]["machines"].append(other)
    directory = _write_source(root, profile, registry=registry)
    (directory / "fixture_reach.json").write_text("private")
    (directory / "personal.png").write_text("private")
    (root / "config/network-local.json.z-limits.json").write_text("private")
    (root / "data/other-machine").mkdir()
    (directory.parent / "1920x1080-manual-focus-040").mkdir()

    def snapshot():
        return {file: file.read_bytes() for file in root.rglob("*") if file.is_file()}

    before = snapshot()
    result = export_profile(root, IP)
    assert before == snapshot()
    assert len(result["registry"]["machines"]) == 1
    assert "private" not in json.dumps(result)
    assert result["calibration"] == profile["calibration"]
    assert result["token"] == profile["token"]
    assert result["config"]["app"]["data_dir"] == "../data"
    assert optics(result["config"]) == {"width": 1920, "height": 1080, "autofocus": False, "focus_absolute": 10}

    destination = tmp_path / "other"
    path = install(destination, IP, {**result, "revision": 1})
    settings = load_settings(path)
    assert settings.app.data_dir == destination / "data"
    assert read_calibration(destination / directory.relative_to(root)) == result["calibration"]


def test_source_link_is_never_read(tmp_path):
    source = _write_source(tmp_path / "source", make_profile(tmp_path))
    try:
        (source / "accuracy_validation.json").symlink_to(tmp_path / "not-present")
    except OSError:
        pytest.skip("This Windows account cannot create a symlink")
    with pytest.raises(ValueError, match="linked path"):
        read_calibration(source)


def test_changed_optics_require_a_matching_new_bed_and_cannot_edit_machine(tmp_path):
    original = make_profile(tmp_path)
    original_bytes = json.dumps(original)
    camera = {**optics(original["config"]), "focus_absolute": 25}
    files = original["calibration"].copy()
    with pytest.raises(ValueError):
        updated_profile(original, camera, files)
    files["profile.json"] = encoded(CalibrationProfileSignature(**camera).to_dict())
    with pytest.raises(ValueError, match="different camera"):
        updated_profile(original, camera, files)
    bed = json.loads(base64.b64decode(files["bed_calibration.json"]))
    bed["provenance"]["camera"]["controls"]["focus_absolute"] = 25
    files["bed_calibration.json"] = encoded(bed)
    candidate = updated_profile(original, camera, files)
    assert candidate["registry"]["machines"][0]["camera_profile_id"] == "1920x1080-manual-focus-025"
    assert candidate["registry"]["machines"][0]["calibration_profile_id"] == "1920x1080-manual-focus-025"
    for key in ("machine", "laser"):
        assert candidate["config"][key] == original["config"][key]
        assert candidate["registry"]["machines"][0][key] == original["registry"]["machines"][0][key]
    with pytest.raises(ValueError):
        updated_profile(original, {**camera, "allow_motion": True}, files)
    assert json.dumps(original) == original_bytes


@pytest.mark.parametrize("problem", [
    "bad_ip", "missing_bed", "wrong_registry", "wrong_config", "wrong_identity", "bad_points",
    "bad_matrix", "wrong_size", "unknown_lens", "camera_control", "wrong_area", "invalid_path",
    "fixture_reach", "invalid_object", "bad_base64", "bad_binding", "duplicate", "overflow",
    "bad_token", "sidecars", "revision", "unsigned_alias", "unsafe_data",
])
def test_reject_malformed_or_stale_home_profile(tmp_path, problem):
    profile = make_profile(tmp_path)
    files = profile["calibration"]
    machine = profile["registry"]["machines"][0]
    bed = json.loads(base64.b64decode(files["bed_calibration.json"]))
    if problem == "bad_ip":
        profile = make_profile(tmp_path / "public", "8.8.8.8")
    elif problem == "wrong_registry":
        machine["machine"]["port"] = "e3bridge://10.0.0.99:8765"
    elif problem == "wrong_config":
        profile["config"]["camera"]["device"] = "e3camera://10.0.0.99:8766"
    elif problem == "wrong_identity":
        machine["camera_profile_id"] = None
    elif problem == "bad_points":
        files["bed_points.json"] = encoded([])
    elif problem == "bad_matrix":
        bed["machine_to_image"][0][0] = 2
    elif problem == "wrong_size":
        bed["image_width"] += 1
    elif problem == "unknown_lens":
        bed["provenance"]["lens_model_id"] = "1" * 64
    elif problem == "camera_control":
        bed["provenance"]["camera"]["controls"]["gain"] += 1
    elif problem == "wrong_area":
        bed["provenance"]["work_area"]["x_max"] += 1
    elif problem == "invalid_path":
        files["../secrets/bridge-token.txt"] = encoded({})
    elif problem == "fixture_reach":
        files["fixture_reach.json"] = encoded({})
    elif problem == "invalid_object":
        files["accuracy_validation.json"] = encoded(1)
    elif problem == "bad_base64":
        files["profile.json"] = "?"
    elif problem == "bad_binding":
        files["camera_endpoint_bindings/" + "a" * 64 + ".json"] = encoded({})
    elif problem == "duplicate":
        files["fine_registration.json"] = base64.b64encode(b'{"a":1,"a":2}').decode()
    elif problem == "overflow":
        files["fine_registration.json"] = base64.b64encode(b'{"a":1e999}').decode()
    elif problem == "bad_token":
        profile["token"] += "\r\n"
    elif problem == "sidecars":
        profile["sidecars"] = {".laser-focus.json": {}}
    elif problem == "revision":
        profile["revision"] = True
    elif problem == "unsigned_alias":
        bed["provenance"]["camera"]["device"] = "e3camera://10.0.0.99:8766"
    elif problem == "unsafe_data":
        profile["config"]["app"]["data_dir"] = "/private"

    files["bed_calibration.json"] = encoded(bed)
    if problem == "missing_bed":
        del files["bed_calibration.json"]
    with pytest.raises(ValueError):
        validate_profile(profile, "8.8.8.8" if problem == "bad_ip" else IP)


def test_original_binding_cannot_be_removed_or_replaced_on_update(tmp_path):
    profile = make_profile(tmp_path)
    binding = "camera_endpoint_bindings/" + "1" * 64 + ".json"
    new = profile["calibration"].copy()
    profile["calibration"][binding] = encoded({"schema_version": 1, "identity": "2" * 64})
    with pytest.raises(ValueError, match="enrolled"):
        updated_profile(profile, optics(profile["config"]), new)
    new[binding] = encoded({"schema_version": 1, "identity": "3" * 64})
    with pytest.raises(ValueError, match="enrolled"):
        updated_profile(profile, optics(profile["config"]), new)


def test_export_handles_staged_windows_paths_and_utf8_bom(tmp_path):
    profile = make_profile(tmp_path)
    root = tmp_path / "staging"
    profile["config"]["app"]["data_dir"] = r"C:\Users\owner\Documents\private\data"
    _write_source(root, profile)
    for name in ("config/network-local.json", "secrets/bridge-token.txt", "data/machines.json"):
        path = root / name
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    result = export_profile(root, IP)
    assert "private" not in json.dumps(result)
    assert result["token"] == profile["token"]


def test_lens_and_bed_model_must_match(tmp_path):
    from laser_aligner.calibration.lens import LensModel

    profile = make_profile(tmp_path)
    files = profile["calibration"]
    lens = LensModel(
        camera_matrix=[[1000., 0., 960.], [0., 1000., 540.], [0., 0., 1.]],
        distortion=[0.] * 5, image_width=1920, image_height=1080,
        rms_error=0., mean_reprojection_error=0., images_used=20, created_at=123.,
    )
    files["lens_calibration.json"] = encoded(lens.to_dict())
    with pytest.raises(ValueError, match="lens"):
        validate_profile(profile, IP)
    bed = json.loads(base64.b64decode(files["bed_calibration.json"]))
    bed["provenance"]["lens_model_id"] = lens.model_id
    files["bed_calibration.json"] = encoded(bed)
    validate_profile(profile, IP)
    files["lens_calibration.json"] = encoded({**lens.to_dict(), "distortion": [0.5] * 5})
    with pytest.raises(ValueError, match="model_id"):
        validate_profile(profile, IP)


def test_imported_alias_still_requires_authenticated_live_camera(tmp_path, monkeypatch):
    from laser_aligner.core.runtime import CoreRuntime

    owner = tmp_path / "owner"
    receiver = tmp_path / "receiver"
    source = make_profile(tmp_path)
    _write_source(owner, source)
    original = CoreRuntime(load_settings(owner / "config/network-local.json")).context
    assert original.bed_calibration_validity()["state"] == "VALID"
    monkeypatch.setattr(original.camera, "calibration_identity", lambda: "a" * 64)
    assert original.bed_calibration_validity()["state"] == "VALID"

    # Simulate a LAN address change with a previously enrolled endpoint.
    new_ip = "10.0.0.99"
    camera = source["config"]["camera"]
    camera["device"] = f"e3camera://{new_ip}:8766"
    for machine in (source["config"]["machine"], source["registry"]["machines"][0]["machine"]):
        machine["port"] = f"e3bridge://{new_ip}:8765"
    (owner / "config/network-local.json").write_text(json.dumps(source["config"]), encoding="utf-8")
    (owner / "data/machines.json").write_text(json.dumps(source["registry"]), encoding="utf-8")
    payload = export_profile(owner, new_ip)
    path = install(receiver, new_ip, {**payload, "revision": 1})
    other = CoreRuntime(load_settings(path)).context
    assert other.bed_calibration_validity()["state"] == "STALE"
    monkeypatch.setattr(other.camera, "calibration_identity", lambda: "b" * 64)
    assert other.bed_calibration_validity()["state"] == "STALE"
    monkeypatch.setattr(other.camera, "calibration_identity", lambda: "a" * 64)
    assert other.bed_calibration_validity()["state"] == "VALID"


def test_import_uses_private_staging_even_with_shared_temp_data_file(tmp_path, monkeypatch):
    import tempfile

    profile = dict(make_profile(tmp_path / "owner"), revision=1)
    temp = tmp_path / "temp"
    temp.mkdir()
    occupied = temp / "data"
    occupied.write_bytes(b"unrelated")
    monkeypatch.setattr(tempfile, "tempdir", str(temp))
    assert install(tmp_path / "client", IP, profile).is_file()
    assert occupied.read_bytes() == b"unrelated"
    assert list(temp.iterdir()) == [occupied]


def test_long_binding_survives_link_sync_and_upgrade(tmp_path, monkeypatch):
    import os
    import shutil

    from laser_aligner import home_setup, state_scope
    from laser_aligner.calibration.camera_identity import CameraEndpointBindings
    from laser_aligner.home_sync import HomeSync
    from laser_aligner.storage import io_path

    monkeypatch.delenv("E3_BRIDGE_TOKEN", raising=False)
    profile = dict(make_profile(tmp_path / "owner"), revision=1)
    key = "1920x1080-manual-focus-010"
    digest = "a" * 64
    binding = f"camera_endpoint_bindings/{digest}.json"
    record = encoded({"schema_version": 1, "identity": "2" * 64})
    profile["calibration"][binding] = record
    monkeypatch.setattr(home_setup, "fetch", lambda ip: profile)
    base = tmp_path / "long-installation"
    root = base / ("scope-" + "x" * max(25, 136 - len(str(base))))
    optical = root / "data/calibration_profiles" / key
    logical = optical / binding
    assert len(str(logical)) > 260
    if os.name == "nt":
        assert str(io_path(logical)).startswith("\\\\?\\")
    try:
        install(root, IP, profile)
        assert read_calibration(optical)[binding] == record
        ids = CameraEndpointBindings(optical)
        assert ids.identity_matches(digest, "2" * 64)
        assert not ids.identity_matches(digest, "3" * 64)
        link = HomeSync(root)
        assert link.startup() == "" and link.enabled
        assert "Restart" in link.prefer_pi()
        assert "Loaded" in HomeSync(root).startup()
        assert read_calibration(optical)[binding] == record
        upgrade = root.with_name(root.name + "-next")
        state_scope.prepare_state_scope(upgrade, root)
        assert read_calibration(upgrade / "data/calibration_profiles" / key)[binding] == record
        assert not CameraEndpointBindings(upgrade / "data/calibration_profiles" / key).identity_matches(digest, "3" * 64)
    finally:
        if base.exists():
            shutil.rmtree(io_path(base, tree=True))


def test_import_reuses_only_identical_orphaned_calibration(tmp_path):
    profile = dict(make_profile(tmp_path / "author"), revision=1)
    root = tmp_path / "client"
    existing = root / "data/calibration_profiles/1920x1080-manual-focus-010/profile.json"
    existing.parent.mkdir(parents=True)
    existing.write_bytes(b"unrelated")
    with pytest.raises(FileExistsError):
        install(root, IP, profile)
    assert existing.read_bytes() == b"unrelated"
    assert not (root / "data/machines.json").exists()
    existing.write_bytes(base64.b64decode(profile["calibration"]["profile.json"]))
    assert install(root, IP, profile).exists()
