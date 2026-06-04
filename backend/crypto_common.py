"""Shared cryptography helpers for AES Secure Vault."""
from Crypto.Hash import SHA256

MAGIC = b"ASV1"
ALGO_AES_GCM = 0x01
ALGO_DES_CBC = 0x02

ALGO_LABELS = {
    ALGO_AES_GCM: "AES-256-GCM",
    ALGO_DES_CBC: "DES (CBC)",
}


def derive_key(passphrase: str, length: int = 32) -> bytes:
    h = SHA256.new()
    h.update(passphrase.encode("utf-8"))
    return h.digest()[:length]


def wrap_payload(algo_id: int, payload: bytes) -> bytes:
    return MAGIC + bytes([algo_id]) + payload


def unwrap_payload(data: bytes) -> tuple[int, bytes]:
    if len(data) >= 5 and data[:4] == MAGIC:
        return data[4], data[5:]
    return ALGO_AES_GCM, data


def detect_algorithm(path: str) -> str:
    from pathlib import Path

    data = Path(path).read_bytes()
    if len(data) >= 5 and data[:4] == MAGIC:
        algo_id = data[4]
        return ALGO_LABELS.get(algo_id, "Unknown")
    if len(data) >= 28:
        return "AES-256-GCM (legacy)"
    return "Unknown"
