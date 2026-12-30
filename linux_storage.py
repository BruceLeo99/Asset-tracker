"""Authenticated file encryption for Linux. Imported only on Linux."""
import os
import stat

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError as exc:
    raise RuntimeError(
        "Linux storage requires cryptography. Check /usr/bin/python3 and the "
        "Ubuntu python3-cryptography package. No plaintext fallback is available."
    ) from exc


HEADER = b"AssetTracker-Linux-v1\0"
NONCE_SIZE = 12


def load_key(path, create):
    if create:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, "wb") as stream:
                stream.write(AESGCM.generate_key(bit_length=256))
                stream.flush()
                os.fsync(stream.fileno())
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError as exc:
        raise ValueError(f"Missing key. Restore the original key at {path}.") from exc
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError(f"Use a private key file owned by you with mode 600 at {path}.")
        key = stream.read(33)
        if len(key) != 32:
            raise ValueError(f"Invalid key. Restore the original key at {path}.")
        return key


class LinuxCipher:
    def __init__(self, path, create):
        self.cipher = AESGCM(load_key(path, create))

    def encrypt(self, data):
        nonce = os.urandom(NONCE_SIZE)
        return HEADER + nonce + self.cipher.encrypt(nonce, data, HEADER)

    def decrypt(self, data):
        if not data.startswith(HEADER):
            raise ValueError("Unrecognized Linux ledger. Windows DPAPI files require the original Windows profile.")
        offset = len(HEADER) + NONCE_SIZE
        if len(data) < offset + 16:
            raise ValueError("Encrypted file is truncated.")
        try:
            return self.cipher.decrypt(data[len(HEADER):offset], data[offset:], HEADER)
        except InvalidTag as exc:
            raise ValueError("Incorrect Linux key or damaged ledger. Check your backup.") from exc
