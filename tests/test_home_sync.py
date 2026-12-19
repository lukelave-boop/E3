import json
from pathlib import Path

import pytest
from test_home_profile import IP, make_profile

from laser_aligner import home_setup as node
from laser_aligner import home_sync
from laser_aligner.home_node import Revisions
from laser_aligner.home_sync import CONFLICT, PENDING, RESTART, HomeSync

KEY = "1920x1080-manual-focus-010"


@pytest.fixture
def lan(tmp_path, monkeypatch):
    monkeypatch.delenv("E3_BRIDGE_TOKEN", raising=False)
    store = Revisions(tmp_path / "db", make_profile(tmp_path), IP)
    monkeypatch.setattr(node, "fetch", lambda ip: json.loads(store.read()))
    monkeypatch.setattr(node, "head", lambda ip: json.loads(store.read(head=True)))
    monkeypatch.setattr(node, "save", lambda ip, data: store.save(data))
    return store


def start(root):
    node.install(root, IP, node.fetch(IP))
    client = HomeSync(root)
    assert client.startup() == "" and client.enabled
    return client


def edit(client, timestamp):
    path = client.profiles / KEY / "bed_calibration.json"
    bed = json.loads(path.read_bytes())
    bed["created_at"] = timestamp
    path.write_text(json.dumps(bed), encoding="utf-8")
    return path


def test_two_clients_and_new_setup(lan, tmp_path):
    a = start(tmp_path / "a")
    b = start(tmp_path / "b")
    assert not a.poll()
    bed = b.profiles / KEY / "bed_calibration.json"
    before = bed.read_bytes()
    edit(a, 4321)
    assert a.poll() == PENDING
    source = edit(a, 4322)
    assert a.poll() == PENDING
    assert "revision 2" in a.poll()
    assert b.poll() == RESTART
    assert bed.read_bytes() == before
    assert "revision 2" in HomeSync(b.root).startup()
    assert bed.read_bytes() == source.read_bytes()
    assert next((b.root / "backups").rglob(bed.name)).read_bytes() == before
    c = start(tmp_path / "c")
    assert (c.profiles / KEY / bed.name).read_bytes() == source.read_bytes()
    assert not c.poll()


def test_conflicting_changes_kept_even_after_restart(lan, tmp_path):
    a, b = start(tmp_path / "a"), start(tmp_path / "b")
    edit(a, 123)
    edit(b, 456)
    assert a.poll() == b.poll() == PENDING
    assert "revision 2" in a.poll()
    assert b.poll() == CONFLICT
    b = HomeSync(b.root)
    assert b.startup() == CONFLICT
    assert "Restart" in b.prefer_pi()
    assert not b.enabled
    assert "revision 2" in HomeSync(b.root).startup()
    assert json.loads(next((b.root / "backups").rglob("bed_calibration.json")).read_bytes())["created_at"] == 456
    assert node.head(IP)["revision"] == 2


def test_manual_install_empty_focus_40_gets_focus_10_without_importing_policy(lan, tmp_path):
    root = tmp_path / "manual"
    profile = node.fetch(IP)
    del profile["revision"], profile["calibration"]
    profile["config"]["camera"]["controls"]["focus_absolute"] = 40
    profile["config"]["machine"]["allow_motion"] = False
    machine = profile["registry"]["machines"][0]
    machine["name"] = "My PC"
    machine["machine"]["allow_motion"] = False
    machine["camera_profile_id"] = machine["calibration_profile_id"] = KEY.replace("010", "040")
    node.install(root, IP, profile)
    client = HomeSync(root)
    assert "revision 1" in client.startup()
    assert json.loads(client.config.read_bytes())["camera"]["controls"]["focus_absolute"] == 10
    active = json.loads(client.registry.read_bytes())["machines"][0]
    assert active["name"] == "My PC"
    assert not active["machine"]["allow_motion"]
    assert active["camera_profile_id"] == KEY
    assert not client.poll()


def test_recover_pending_offline_save_and_missing_map(lan, tmp_path, monkeypatch):
    client = start(tmp_path / "a")
    path = edit(client, 999)
    with monkeypatch.context() as patch:
        patch.setattr(node, "fetch", lambda ip: (_ for _ in ()).throw(TimeoutError()))
        assert "unavailable" in HomeSync(client.root).startup()
    client = HomeSync(client.root)
    assert client.startup() == PENDING
    assert client.poll() == PENDING
    assert "revision 2" in client.poll()
    path.unlink()
    assert "incomplete" in client.poll()
    assert node.head(IP)["revision"] == 2


def test_rollback_on_config_write_error(lan, tmp_path, monkeypatch):
    a, b = start(tmp_path / "a"), start(tmp_path / "b")
    bed = b.profiles / KEY / "bed_calibration.json"
    before = [path.read_bytes() for path in (bed, b.config, b.registry, b.marker)]
    edit(a, 88)
    a.poll()
    a.poll()
    write = home_sync.atomic_write_json

    def fail(path: Path, data):
        if path == b.config:
            raise OSError
        write(path, data)

    monkeypatch.setattr(home_sync, "atomic_write_json", fail)
    assert "unavailable" in HomeSync(b.root).startup()
    assert before == [path.read_bytes() for path in (bed, b.config, b.registry, b.marker)]


def test_other_credential_and_changed_machine_never_upload(lan, tmp_path, monkeypatch):
    a = start(tmp_path / "a")
    edit(a, 900)
    with monkeypatch.context() as patch:
        patch.setattr(node, "fetch", lambda ip: dict(json.loads(lan.read()), token="b" * 32))
        client = HomeSync(a.root)
        assert "credential" in client.startup() and not client.enabled
    registry = json.loads(a.registry.read_bytes())
    registry["active_machine_id"] = "another"
    a.registry.write_text(json.dumps(registry), encoding="utf-8")
    assert "retry" in a.poll()
    assert node.head(IP)["revision"] == 1


def test_other_spot_offset_keeps_machine_state_separate(lan, tmp_path):
    a = start(tmp_path / "a")
    registry = json.loads(a.registry.read_bytes())
    registry["machines"][0]["laser"]["spot_offset_x_mm"] = 1.25
    a.registry.write_text(json.dumps(registry), encoding="utf-8")
    assert "geometry" in a.poll()
    b = HomeSync(a.root)
    assert "offset" in b.startup() and not b.enabled
    assert json.loads(a.registry.read_bytes()) == registry
    assert node.head(IP)["revision"] == 1
