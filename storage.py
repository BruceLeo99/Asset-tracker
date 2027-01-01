"""Single-process store. Only encrypted snapshots are written to disk."""
import base64
import ctypes as ct
import os
import sys
import tempfile
import threading
from contextlib import closing, contextmanager
from datetime import datetime
from uuid import uuid4

from database import VERSION, connect, initialize
from ledger import audit, command, snapshot


class Blob(ct.Structure):
    _fields_ = [("size", ct.c_uint32), ("data", ct.c_void_p)]


def dpapi(data, decrypt=False):
    if len(data) >= 2**32:
        raise ValueError("Database exceeds the storage limit.")
    buf = ct.create_string_buffer(data)
    source = Blob(len(data), ct.addressof(buf))
    output = Blob()
    api = ct.WinDLL("crypt32", use_last_error=True)
    fn = api.CryptUnprotectData if decrypt else api.CryptProtectData
    if not fn(ct.byref(source), None, None, None, None, 1, ct.byref(output)):
        raise ValueError("Windows could not unlock or protect this file. Check your Windows profile and backup.")
    try:
        return ct.string_at(output.data, output.size)
    finally:
        ct.windll.kernel32.LocalFree(ct.c_void_p(output.data))


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        name = temp.name
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
        except BaseException:
            temp.close()
            os.unlink(name)
            raise
    try:
        with open(name, "rb") as check:
            if check.read() != data:
                raise OSError("Temporary file verification failed.")
        os.replace(name, path)
    except BaseException:
        os.unlink(name)
        raise


def validate(db):
    if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or db.execute(
            "PRAGMA foreign_key_check").fetchone():
        raise ValueError("Database integrity check failed.")
    if db.execute("PRAGMA user_version").fetchone()[0] >= 3:
        if db.execute("""SELECT t.id FROM transactions t JOIN postings p ON t.id=p.tx
            LEFT JOIN allocations x ON x.tx=t.id LEFT JOIN categories c ON c.id=x.category
            WHERE t.category IS NOT NULL GROUP BY t.id
            HAVING coalesce(sum(x.minor),0)<>abs(p.minor) OR min(c.kind=t.kind)=0 LIMIT 1""").fetchone():
            raise ValueError("Invalid category allocations.")
    for table in ("transactions", "accounts", "postings", "categories", "audit", "currencies"):
        db.execute(f"SELECT 1 FROM {table} LIMIT 1")
    if db.execute("""SELECT t.id FROM transactions t LEFT JOIN postings p ON t.id=p.tx
            LEFT JOIN accounts a ON p.account=a.id GROUP BY t.id HAVING
            CASE t.kind
             WHEN 'transfer' THEN count(p.account)<>2 OR min(minor)<>-max(minor) OR count(DISTINCT currency)<>1
             WHEN 'exchange' THEN count(p.account)<>2 OR min(minor)>=0 OR max(minor)<=0 OR count(DISTINCT currency)<>2
             ELSE count(p.account)<>1 OR (kind='expense' AND min(minor)>0) OR (kind='income' AND min(minor)<0)
            END LIMIT 1""").fetchone():
        raise ValueError("Invalid ledger postings.")


class Store:
    def __init__(self, path, demo=False, *, key_dir=None):
        self.undo = None
        self.path = path
        self.demo = demo
        self.prefix = b"AssetTracker/demo/" if demo else b"AssetTracker/personal/"
        self.folder = path.parent / "backups" / path.stem
        self.folder.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.version = uuid4().hex
        self.linux = None
        if sys.platform == "linux":
            from linux_storage import LinuxCipher, HEADER

            create = not path.exists() and not self.backups()
            if path.exists():
                with path.open("rb") as stream:
                    header = stream.read(len(HEADER))
                create = header.startswith(b"SQLite format 3") and not self.backups()
                if not header.startswith((HEADER, b"SQLite format 3")):
                    raise ValueError("Expected a Linux ledger. Windows files require the original Windows profile.")
            keys = key_dir if key_dir is not None else path.parent / ".keys"
            self.linux = LinuxCipher(keys / ("demo.key" if demo else "personal.key"), create)
        elif sys.platform != "win32":
            raise RuntimeError("Asset Tracker supports Windows and Linux.")
        if not path.exists():
            if self.backups():
                raise ValueError("Database missing. Recover a backup before starting.")
            with self.open() as db:
                initialize(db, demo)
                self.save(db)
        else:
            raw = path.read_bytes()
            if raw.startswith(b"SQLite format 3"):
                if any(path.with_name(path.name + suffix).exists() for suffix in ("-wal", "-journal", "-shm")):
                    raise ValueError("Close the old application and recover pending SQLite changes first.")
                with self.open(raw) as db:
                    validate(db)
                    self.backup(self.protect(raw), "migration")
                    initialize(db)
                    self.save(db)
            else:
                with self.open(self.unlock(raw)) as db:
                    validate(db)
                    if db.execute("PRAGMA user_version").fetchone()[0] != VERSION:
                        self.backup(raw, "migration")
                        initialize(db)
                        self.save(db)

    @contextmanager
    def open(self, raw=None):
        with closing(connect(":memory:")) as db:
            if raw is not None:
                db.deserialize(raw)
            db.execute("PRAGMA temp_store=MEMORY")
            db.execute("PRAGMA foreign_keys=ON")
            yield db

    def protect(self, raw):
        plain = self.prefix + raw
        encrypted = self.linux.encrypt(plain) if self.linux else dpapi(plain)
        if self.unlock(encrypted) != raw:
            raise ValueError("Encrypted file verification failed.")
        return encrypted

    def unlock(self, data):
        plain = self.linux.decrypt(data) if self.linux else dpapi(data, True)
        if not plain.startswith(self.prefix):
            raise ValueError("Backup belongs to a different ledger.")
        return plain[len(self.prefix):]

    def save(self, db):
        validate(db)
        atomic_write(self.path, self.protect(db.serialize()))
        self.version = uuid4().hex

    def backups(self):
        return sorted((p.name for p in self.folder.glob("*.atb") if p.is_file()), reverse=True)

    def backup(self, encrypted, reason):
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        path = self.folder / f"{stamp}_{reason}.atb"
        atomic_write(path, encrypted)
        if path.read_bytes() != encrypted:
            raise ValueError("Backup verification failed.")
        return path.name

    def receipt(self, key):
        with self.lock, self.open(self.unlock(self.path.read_bytes())) as db:
            row = db.execute("""SELECT name,content FROM receipts JOIN transactions ON tx=id
                                WHERE tx=? AND NOT voided""", (key,)).fetchone()
            if not row:
                raise ValueError("Receipt unavailable.")
            return dict(name=row[0], content=base64.b64encode(row[1]).decode())

    def verify_currencies(self):
        """Exercise the normal ledger calculations for every registered currency."""
        with self.lock, self.open(self.unlock(self.path.read_bytes())) as db:
            codes = [row[0] for row in db.execute("SELECT code FROM currencies ORDER BY code")]
            if not codes:
                raise ValueError("No registered currencies to verify.")
            for code in codes:
                try:
                    snapshot(db, code)
                except ValueError as exc:
                    raise ValueError(f"Verification failed for {code}. {exc}") from exc
            return codes

    def read(self, currency, compare="", **params):
        with self.lock, self.open(self.unlock(self.path.read_bytes())) as db:
            # Use one ledger version and one date boundary for the entire selection.
            primary = snapshot(db, currency, **params)
            others = []
            for code in dict.fromkeys(compare.split(",")):
                if code == currency or code not in primary["currencies"]:
                    continue  # A restore or undo may have removed a previously selected code.
                view = snapshot(db, code, primary["start"], primary["end"])
                for shared in ("currencies", "categories", "directory"):
                    del view[shared]
                others.append(dict(view, code=code))
            return dict(primary, code=currency, others=others, undo=self.undo[1] if self.undo else None,
                        demo=self.demo, backups=self.backups(), version=self.version,
                        storage="linux" if self.linux else "windows")

    def write(self, action, currency, version, **params):
        with self.lock:
            if version != self.version:
                raise ValueError("Ledger changed. Refresh before saving.")
            current = self.path.read_bytes()
            raw = self.unlock(current)
            if action == "backup":
                self.backup(current, "manual")
                return
            if action == "undo":
                if not self.undo:
                    raise ValueError("Nothing to undo.")
                with self.open(self.unlock(self.undo[0])) as db:
                    with db:
                        audit(db, "database", 0, "undo", operation=self.undo[1])
                    self.backup(current, "before-undo")
                    self.save(db)
                self.undo = None
                return
            if action == "restore":
                name = params["name"]
                if name not in self.backups():
                    raise ValueError("Choose an existing backup.")
                raw = self.unlock((self.folder / name).read_bytes())
                with self.open(raw) as db:
                    validate(db)
                    initialize(db)
                    rollback = self.backup(current, "before-restore")
                    with db:
                        audit(db, "database", 0, "restore", backup=name, rollback=rollback)
                    self.save(db)
                self.undo = None
                return
            with self.open(raw) as db:
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    command(db, action, currency, **params)
                today = datetime.now().strftime("%Y-%m-%d")
                if not any(self.folder.glob(today + "_*_daily.atb")):
                    self.backup(current, "daily")
                self.save(db)
                self.undo = (current, f"{action} · {currency}")
