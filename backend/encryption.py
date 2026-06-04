"""
Encryption utilities for AES Secure Vault.

Supports AES-256-GCM (authenticated) and DES-CBC (educational).
New files use an ASV1 header for algorithm detection.
Legacy AES files (nonce + tag + ciphertext only) remain supported.
"""
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from pathlib import Path
import os

from backend.crypto_common import ALGO_AES_GCM, derive_key, wrap_payload
from backend import des_crypto

SUPPORTED_ALGORITHMS = ("aes", "des")


def _encrypt_aes_gcm(plaintext: bytes, passphrase: str) -> bytes:
    key = derive_key(passphrase)
    nonce = get_random_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)
    return wrap_payload(ALGO_AES_GCM, nonce + tag + ciphertext)


def _resolve_output_path(input_path: Path, out_dir: str | None) -> Path:
    if out_dir:
        output_target = Path(out_dir)
        if output_target.exists() and output_target.is_dir():
            out_path = output_target / (input_path.name + ".enc")
        elif str(out_dir).endswith(os.path.sep) or str(out_dir).endswith("/"):
            output_target.mkdir(parents=True, exist_ok=True)
            out_path = output_target / (input_path.name + ".enc")
        else:
            out_path = output_target
    else:
        out_path = input_path.parent / (input_path.name + ".enc")

    if out_path.suffix != ".enc":
        out_path = out_path.with_suffix(".enc")
    return out_path


def encrypt_file(
    input_path: str,
    passphrase: str,
    out_dir: str | None = None,
    algorithm: str = "aes",
) -> str:
    """
    Encrypt a file with the chosen algorithm.

    algorithm: "aes" (AES-256-GCM) or "des" (DES-CBC, educational).
    """
    algo = algorithm.lower().strip()
    if algo not in SUPPORTED_ALGORITHMS:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    p = Path(input_path)
    if not p.exists() or not p.is_file():
        raise FileNotFoundError("Input file not found.")

    plaintext = p.read_bytes()
    if algo == "aes":
        blob = _encrypt_aes_gcm(plaintext, passphrase)
    else:
        blob = des_crypto.encrypt_bytes(plaintext, passphrase)

    out_path = _resolve_output_path(p, out_dir)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(blob)
    return str(out_path)
