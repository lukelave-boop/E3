import base64
import hashlib
import ipaddress
import json
import os
import shutil
import socket
import sqlite3
import ssl
import struct
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest
from test_home_profile import IP, encoded, make_profile

from laser_aligner import home_node as node
from laser_aligner import home_setup


@pytest.fixture
def store(tmp_path):
    return node.Revisions(tmp_path / "revisions.db", make_profile(tmp_path), IP)


def _change(store):
    profile = json.loads(store.read())
    files = profile["calibration"]
    bed = json.loads(base64.b64decode(files["bed_calibration.json"]))
    bed["created_at"] += 1
    files["bed_calibration.json"] = encoded(bed)
    return {
        "token": profile["token"],
        "revision": profile["revision"],
        "camera": {"width": 1920, "height": 1080, "autofocus": False, "focus_absolute": 10},
        "calibration": files,
    }


def _request(command, payload=None):
    data = command
    if payload is not None:
        data += struct.pack("!I", len(payload)) + payload
    conn = Mock()
    # Deliberately return one byte per read.
    conn.recv.side_effect = (data[index : index + 1] for index in range(len(data) + 1))
    return conn


def test_revisions_reopen_restore_and_snapshot_retention(store, tmp_path):
    original = json.loads(store.read())
    assert original["revision"] == 1
    for revision in range(2, node.KEEP + 3):
        assert store.save(_change(store)) == {"ok": True, "revision": revision}
    assert len(store.history()) == node.KEEP + 1
    if os.name == "posix":
        assert not store.path.stat().st_mode & 0o077
    seed = {key: val for key, val in original.items() if key != "revision"}
    reopened = node.Revisions(store.path, seed, IP)
    assert reopened.read() == store.read()
    with pytest.raises(ValueError, match="Missing"):
        reopened.restore(2)
    assert reopened.restore(1) == node.KEEP + 3
    assert json.loads(store.read()) == {**original, "revision": node.KEEP + 3}
    with pytest.raises(ValueError, match="Seed"):
        node.Revisions(store.path, {**seed, "token": "b" * 32}, IP)


def test_corrupt_head_fails_closed_until_local_restore(store):
    seed = json.loads(store.read())
    del seed["revision"]
    store.save(_change(store))
    connection = sqlite3.connect(store.path)
    try:
        with connection:
            connection.execute("UPDATE snapshots SET payload=? WHERE revision=2", (b"?",))
    finally:
        connection.close()
    with pytest.raises(ValueError, match="damaged"):
        store.read()
    with pytest.raises(ValueError, match="damaged"):
        node.Revisions(store.path, seed, IP)
    local = node.Revisions(store.path, seed, IP, maintenance=True)
    assert local.restore(1) == 3
    assert json.loads(node.Revisions(store.path, seed, IP).read()) == {**seed, "revision": 3}


def test_concurrent_writes_cannot_lose_a_revision(store):
    pending = _change(store)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(store.save, [pending, pending]))
    assert {"ok": True, "revision": 2} in results
    assert {"ok": False, "error": "conflict"} in results
    assert json.loads(store.read())["calibration"] == pending["calibration"]
    assert json.loads(store.read(head=True)) == {"revision": 2}


def test_database_failure_does_not_advance_revision(store):
    pending = _change(store)
    original = store.read()
    connection = sqlite3.connect(store.path)
    try:
        connection.execute("CREATE TRIGGER no_write BEFORE INSERT ON snapshots BEGIN SELECT RAISE(ABORT,'test'); END;")
    finally:
        connection.close()
    with pytest.raises(sqlite3.Error):
        store.save(pending)
    assert store.read() == original


@pytest.mark.parametrize(
    "override",
    [
        {"revision": True},
        {"config": {"allow_motion": True}},
        {"token": "wrong"},
        {"calibration": {"../unexpected": "AA=="}},
        {"camera": {}},
        {"revision": 2},
    ],
)
def test_rejected_requests_leave_profile_unchanged(store, override):
    original = store.read()
    pending = {**_change(store), **override}
    response = node._respond(_request(b"E3SAVE1\n", node._encode(pending)), store)
    assert json.loads(response)["ok"] is False
    assert store.read() == original


def test_frames_bounded_and_unambiguous(store):
    for command in [
        b"E3SAVE1\n" + struct.pack("!I", node.LIMIT + 1),
        b"E3SAVE1\n" + struct.pack("!I", 12) + b"{}",
        b"E3SAVE1\n" + struct.pack("!I", 13) + b'{"t":1,"t":2}',
    ]:
        assert json.loads(node._respond(_request(command), store)) == {"ok": False, "error": "invalid"}
    with pytest.raises(ValueError, match="Unknown"):
        node._respond(_request(b"E3REST1\n"), store)
    assert json.loads(node._respond(_request(b"E3HEAD1\n"), store)) == {"revision": 1}
    assert node._respond(_request(b"E3HOME1\n"), store) == store.read()


def test_discovery_restricted_to_trusted_subnet():
    udp = Mock()
    local = ipaddress.IPv4Interface("10.67.41.18/24")
    query = b"E3HOME1?" + bytes(range(16))
    valid = ("10.67.41.13", 49152)
    for ip in ("100.100.5.6", "127.0.0.1", "10.67.42.1", "10.67.41.255", "10.67.41.0", "10.67.41.18"):
        udp.recvfrom.return_value = query, (ip, 49152)
        node._discover(udp, local)
    udp.recvfrom.return_value = query + b"extra", valid
    node._discover(udp, local)
    udp.sendto.assert_not_called()
    udp.recvfrom.return_value = query, valid
    node._discover(udp, local)
    udp.sendto.assert_called_once_with(b"E3HOME1!" + bytes(range(16)), valid)


@pytest.mark.skipif(sys.platform != "linux" or not shutil.which("openssl"), reason="Linux Pi TLS integration")
def test_tls_profile_exchange_and_write(store, tmp_path, monkeypatch):
    cert, key = tmp_path / "test.crt", tmp_path / "test.key"
    subprocess.run(
        [
            "openssl",
            "req",
            "-new",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=localhost",
            "-keyout",
            str(key),
            "-out",
            str(cert),
        ],
        capture_output=True,
        check=True,
    )
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.minimum_version = ssl.TLSVersion.TLSv1_3
    server.load_cert_chain(cert, key)

    ip = "127.0.0.1"
    with socket.socket() as listener, ThreadPoolExecutor(max_workers=1) as pool:
        listener.bind((ip, 0))
        listener.listen()
        listener.settimeout(5)
        monkeypatch.setattr(home_setup, "PORT", listener.getsockname()[1])

        def serve_once():
            raw, _ = listener.accept()
            slots = threading.BoundedSemaphore(1)
            assert slots.acquire(False)
            node._client(raw, server, store, slots)
            assert slots.acquire(False)

        def exchange(method, *args):
            worker = pool.submit(serve_once)
            try:
                return method(ip, *args)
            finally:
                worker.result()

        monkeypatch.setattr(home_setup, "PIN", "0" * 64)
        with pytest.raises(ValueError, match="Unrecognized"):
            exchange(home_setup.fetch)
        der = ssl.PEM_cert_to_DER_cert(cert.read_text(encoding="ascii"))
        monkeypatch.setattr(home_setup, "PIN", hashlib.sha256(der).hexdigest())
        assert exchange(home_setup.fetch) == json.loads(store.read())
        pending = _change(store)
        invalid = {**pending, "calibration": {}}
        assert exchange(home_setup.save, invalid) == {"ok": False, "error": "invalid"}
        assert exchange(home_setup.save, pending) == {"ok": True, "revision": 2}
        assert exchange(home_setup.save, pending) == {"ok": False, "error": "conflict"}
        assert exchange(home_setup.head) == {"revision": 2}
        assert exchange(home_setup.fetch)["calibration"] == pending["calibration"]
