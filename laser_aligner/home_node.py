"""Opt-in Raspberry Pi service for E3 Home. No controller or camera access."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import secrets
import selectors
import socket
import sqlite3
import ssl
import stat
import struct
import sys
import threading
import time
from contextlib import closing, contextmanager
from pathlib import Path

from .home_profile import updated_profile, validate_profile
from .home_setup import LIMIT, NETWORKS, PORT
from .storage import strict_json_loads

# Keep the original seed plus a bounded rolling history on the Pi's SD card.
KEEP = 10


def _encode(value):
    encoded = json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()
    if len(encoded) > LIMIT:
        raise ValueError("Home profile too large")
    return encoded


def _decode(data):
    profile = strict_json_loads(data.decode("utf-8"))
    if not isinstance(profile, dict):
        raise ValueError("Expected a JSON object")
    return profile


class Revisions:
    """A private local SQLite log. Each snapshot is complete and immutable."""

    def __init__(self, path: Path, seed: dict, host: str, *, maintenance: bool = False):
        if "revision" in seed:
            raise ValueError("Expected an unversioned Home seed")
        validate_profile(seed, host)
        self.host = host
        self.path = path
        self.token = seed["token"].encode()
        try:
            path.touch(mode=0o600, exist_ok=False)
        except FileExistsError:
            pass
        mode = path.lstat().st_mode
        if not stat.S_ISREG(mode) or (os.name == "posix" and mode & 0o077):
            raise ValueError("Expected a private regular database file")
        with self._db(write=True) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS snapshots (revision INTEGER PRIMARY KEY,"
                " created TEXT DEFAULT CURRENT_TIMESTAMP, payload BLOB NOT NULL, digest BLOB NOT NULL)"
            )
            if self._latest(db) is None:
                self._append(db, 1, seed)
            elif _encode(self._profile(db, 1)) != _encode(seed):
                raise ValueError("Seed does not match existing Home database")
            elif not maintenance:
                # Local history and restore must still work if the latest row
                # is damaged. Serving always requires a healthy head.
                self._profile(db, self._latest(db))

    @contextmanager
    def _db(self, *, write=False):
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            if write:
                db.execute("PRAGMA synchronous=FULL")
                db.execute("BEGIN IMMEDIATE")
            else:
                db.execute("BEGIN")
            yield db

    @staticmethod
    def _latest(db):
        return db.execute("SELECT max(revision) FROM snapshots").fetchone()[0]

    @staticmethod
    def _raw(db, revision):
        row = db.execute("SELECT payload,digest FROM snapshots WHERE revision=?", (revision,)).fetchone()
        if not row or hashlib.sha256(row[0]).digest() != row[1]:
            raise ValueError("Missing or damaged Home revision")
        return row[0]

    def _profile(self, db, revision):
        profile = _decode(self._raw(db, revision))
        if profile.pop("revision") != revision:
            raise ValueError("Inconsistent Home revision")
        validate_profile(profile, self.host)
        return profile

    def _append(self, db, revision, profile):
        validate_profile(profile, self.host)
        data = _encode({**profile, "revision": revision})
        db.execute(
            "INSERT INTO snapshots(revision,payload,digest) VALUES (?,?,?)",
            (revision, data, hashlib.sha256(data).digest()),
        )
        db.execute("DELETE FROM snapshots WHERE revision > 1 AND revision <= ?", (revision - KEEP,))

    def read(self, *, head=False):
        with self._db() as db:
            revision = self._latest(db)
            return _encode({"revision": revision}) if head else self._raw(db, revision)

    def save(self, request):
        token = request.get("token")
        if not isinstance(token, str) or not secrets.compare_digest(token.encode(), self.token):
            return {"ok": False, "error": "unauthorized"}
        if set(request) != {"token", "revision", "camera", "calibration"} or type(request["revision"]) is not int:
            return {"ok": False, "error": "invalid"}
        with self._db(write=True) as db:
            revision = self._latest(db)
            if request["revision"] != revision:
                return {"ok": False, "error": "conflict"}
            current = self._profile(db, revision)
            candidate = updated_profile(current, request["camera"], request["calibration"])
            if candidate != current:
                revision += 1
                self._append(db, revision, candidate)
        return {"ok": True, "revision": revision}

    def history(self):
        with self._db() as db:
            return db.execute("SELECT revision,created FROM snapshots ORDER BY revision DESC").fetchall()

    def restore(self, revision):
        # Local maintenance only. Never reuse a revision that old PCs may still hold.
        with self._db(write=True) as db:
            previous = self._profile(db, revision)
            latest = self._latest(db) + 1
            self._append(db, latest, previous)
        return latest


def _read_exact(conn, count, deadline):
    if count <= 0 or count > LIMIT:
        raise ValueError("Unexpected request length")
    result = bytearray()
    while len(result) < count:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        conn.settimeout(remaining)
        part = conn.recv(min(65536, count - len(result)))
        if not part:
            raise ValueError("Incomplete request")
        result.extend(part)
    return result


def _respond(conn, store):
    deadline = time.monotonic() + 10
    command = _read_exact(conn, 8, deadline)
    if command in (b"E3HOME1\n", b"E3HEAD1\n"):
        return store.read(head=command == b"E3HEAD1\n")
    if command == b"E3SAVE1\n":
        try:
            size = struct.unpack("!I", _read_exact(conn, 4, deadline))[0]
            request = _decode(_read_exact(conn, size, deadline))
            return _encode(store.save(request))
        except (ValueError, RecursionError, KeyError, TypeError, OverflowError):
            return _encode({"ok": False, "error": "invalid"})
    raise ValueError("Unknown Home request")


def _client(raw, context, store, slots):
    try:
        with raw:
            raw.settimeout(3)
            with context.wrap_socket(raw, server_side=True) as conn:
                response = _respond(conn, store)
                conn.settimeout(10)
                conn.sendall(response)
                # Fetch reads to EOF. Signal a complete record before closing TCP.
                conn.settimeout(2)
                conn.unwrap().close()
    except (OSError, ValueError, sqlite3.Error):
        # Do not echo malformed profile data, credentials or storage errors.
        pass
    finally:
        slots.release()


def _interface(name):
    if sys.platform != "linux":
        raise RuntimeError("The Home node requires Linux")
    import fcntl

    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", name) or not (Path("/sys/class/net") / name / "device").exists():
        raise ValueError("Select a physical Home network interface")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        ifreq = struct.pack("256s", name.encode())

        def address(op):
            return socket.inet_ntoa(fcntl.ioctl(sock.fileno(), op, ifreq)[20:24])

        local = ipaddress.IPv4Interface((address(0x8915), address(0x891B)))  # SIOCGIFADDR, SIOCGIFNETMASK
    if not any(local.network.subnet_of(net) for net in NETWORKS):
        raise ValueError("A private Home subnet is required")
    return local


def _allowed(local, ip):
    peer = ipaddress.IPv4Address(ip)
    return peer in local.network and peer not in (
        local.ip,
        local.network.network_address,
        local.network.broadcast_address,
    )


def _discover(udp, local):
    query, peer = udp.recvfrom(128)
    if _allowed(local, peer[0]) and len(query) == 24 and query.startswith(b"E3HOME1?"):
        udp.sendto(b"E3HOME1!" + query[8:], peer)


def serve(interface, local, context, store):
    # Restrict both sockets to the actual ingress device, including broadcasts.
    # UDP binds wildcard because limited broadcasts are not addressed to local.ip.
    slots = threading.BoundedSemaphore(2)
    with (
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp,
        socket.socket() as tcp,
        selectors.DefaultSelector() as sel,
    ):
        for sock, host in ((udp, ""), (tcp, str(local.ip))):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, interface.encode() + b"\0")
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, 1)
            if sock is tcp:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((host, PORT))
            sel.register(sock, selectors.EVENT_READ)
        tcp.listen(4)
        while True:
            for key, _ in sel.select():
                if key.fileobj is udp:
                    _discover(udp, local)
                else:
                    raw, peer = tcp.accept()
                    if not _allowed(local, peer[0]) or not slots.acquire(blocking=False):
                        raw.close()
                        continue
                    threading.Thread(target=_client, args=(raw, context, store, slots), daemon=True).start()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--cert", type=Path)
    parser.add_argument("--key", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--history", action="store_true")
    action.add_argument("--restore", type=int)
    args = parser.parse_args()
    os.umask(0o077)
    local = _interface(args.interface)
    with args.profile.open("rb") as source:
        seed = source.read(LIMIT + 1)
    if len(seed) > LIMIT:
        parser.error("Home seed too large")
    store = Revisions(args.state, _decode(seed), str(local.ip), maintenance=args.history or args.restore is not None)
    if args.history:
        for revision, created in store.history():
            print(f"{revision}  {created} UTC")
    elif args.restore is not None:
        print(f"Restored as revision {store.restore(args.restore)}")
    else:
        if not args.cert or not args.key:
            parser.error("Serving requires --cert and --key")
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_3
        context.load_cert_chain(args.cert, args.key)
        serve(args.interface, local, context, store)


if __name__ == "__main__":
    main()
