"""
Decryption utilities for AES Secure Vault.

Auto-detects algorithm from ASV1 header or legacy AES layout.
"""
from Crypto.Cipher import AES
from pathlib import Path
import os

from backend.crypto_common import (
    ALGO_AES_GCM,
    ALGO_DES_CBC,
    unwrap_payload,
)
from backend import des_crypto
from backend.crypto_common import derive_key


def _decrypt_aes_gcm(payload: bytes, passphrase: str) -> bytes:
    if len(payload) < 28:
        raise ValueError("Invalid encrypted file format.")
    nonce = payload[:12]
    tag = payload[12:28]
    ciphertext = payload[28:]
    key = derive_key(passphrase)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        return cipher.decrypt_and_verify(ciphertext, tag)
    except ValueError:
        raise ValueError("Decryption failed — wrong key or corrupted file.")


def _resolve_output_path(encrypted_path: Path, out_dir: str | None) -> Path:
    original_name = encrypted_path.name
    if original_name.endswith(".enc"):
        original_name = original_name[:-4]
    else:
        original_name = original_name + "_decrypted"

    if out_dir:
        output_target = Path(out_dir)
        if output_target.exists() and output_target.is_dir():
            out_path = output_target / original_name
        elif str(out_dir).endswith(os.path.sep) or str(out_dir).endswith("/"):
            output_target.mkdir(parents=True, exist_ok=True)
            out_path = output_target / original_name
        else:
            out_path = output_target
    else:
        out_path = encrypted_path.parent / original_name

    if out_path.exists():
        out_path = out_path.with_stem(out_path.stem + "_decrypted")
    return out_path


def decrypt_file(
    encrypted_path: str,
    passphrase: str,
    out_dir: str | None = None,
) -> str:
    p = Path(encrypted_path)
    if not p.exists() or not p.is_file():
        raise FileNotFoundError("Encrypted file not found.")

    data = p.read_bytes()
    algo_id, payload = unwrap_payload(data)

    if algo_id == ALGO_AES_GCM:
        plaintext = _decrypt_aes_gcm(payload, passphrase)
    elif algo_id == ALGO_DES_CBC:
        try:
            plaintext = des_crypto.decrypt_bytes(payload, passphrase)
        except ValueError as exc:
            raise ValueError("Decryption failed — wrong key or corrupted file.") from exc
    else:
        raise ValueError("Unsupported or unknown encryption format.")

    out_path = _resolve_output_path(p, out_dir)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(plaintext)
    return str(out_path)