from __future__ import annotations

import base64
import hashlib
import hmac
import os
import shutil
import subprocess
import textwrap


MAGIC = "GNOTES-ENC-V2"
KDF_ITERATIONS = 300_000
SALT_SIZE = 16
IV_SIZE = 16
TAG_SIZE = 32
KEY_SIZE = 32


class CryptoError(Exception):
    pass


def _openssl() -> str:
    path = shutil.which("openssl")
    if not path:
        raise CryptoError("openssl não encontrado no PATH.")
    return path


def _derive_keys(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    material = hashlib.pbkdf2_hmac(
        "sha256",
        passphrase.encode("utf-8"),
        salt,
        KDF_ITERATIONS,
        dklen=KEY_SIZE * 2,
    )
    return material[:KEY_SIZE], material[KEY_SIZE:]


def _aes_cbc(data: bytes, key: bytes, iv: bytes, decrypt: bool = False) -> bytes:
    command = [
        _openssl(),
        "enc",
        "-aes-256-cbc",
        "-K",
        key.hex(),
        "-iv",
        iv.hex(),
    ]
    if decrypt:
        command.append("-d")
    result = subprocess.run(command, input=data, capture_output=True)
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise CryptoError(message or "Falha no openssl.")
    return result.stdout


def is_encrypted(text: str) -> bool:
    return text.lstrip().startswith(MAGIC)


def encrypt_text(text: str, passphrase: str) -> str:
    if not passphrase:
        raise CryptoError("Passphrase vazia.")
    salt = os.urandom(SALT_SIZE)
    iv = os.urandom(IV_SIZE)
    encryption_key, mac_key = _derive_keys(passphrase, salt)
    ciphertext = _aes_cbc(text.encode("utf-8"), encryption_key, iv)
    tag = hmac.new(mac_key, salt + iv + ciphertext, hashlib.sha256).digest()
    payload = base64.b64encode(salt + iv + tag + ciphertext).decode("ascii")
    body = "\n".join(textwrap.wrap(payload, 76))
    return f"{MAGIC}\n{body}\n"


def decrypt_text(text: str, passphrase: str) -> str:
    if not passphrase:
        raise CryptoError("Passphrase vazia.")
    stripped = text.lstrip()
    if not stripped.startswith(MAGIC):
        raise CryptoError("Formato criptografado não reconhecido.")
    lines = stripped.splitlines()
    body = "".join(line.strip() for line in lines[1:] if line.strip())
    if not body:
        raise CryptoError("Conteúdo criptografado vazio.")
    try:
        raw = base64.b64decode(body, validate=True)
    except Exception as exc:
        raise CryptoError("Base64 inválido.") from exc
    if len(raw) < SALT_SIZE + IV_SIZE + TAG_SIZE:
        raise CryptoError("Conteúdo criptografado truncado.")
    salt = raw[:SALT_SIZE]
    iv = raw[SALT_SIZE : SALT_SIZE + IV_SIZE]
    tag = raw[SALT_SIZE + IV_SIZE : SALT_SIZE + IV_SIZE + TAG_SIZE]
    ciphertext = raw[SALT_SIZE + IV_SIZE + TAG_SIZE :]
    encryption_key, mac_key = _derive_keys(passphrase, salt)
    expected = hmac.new(mac_key, salt + iv + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise CryptoError("Passphrase incorreta ou nota corrompida.")
    try:
        plaintext = _aes_cbc(ciphertext, encryption_key, iv, decrypt=True)
        return plaintext.decode("utf-8")
    except (CryptoError, UnicodeDecodeError) as exc:
        raise CryptoError("Falha ao descriptografar a nota.") from exc
