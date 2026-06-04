"""DES-CBC encryption for educational comparison (not for production use)."""
from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

from backend.crypto_common import ALGO_DES_CBC, derive_key, wrap_payload


def encrypt_bytes(plaintext: bytes, passphrase: str) -> bytes:
    key = derive_key(passphrase, length=8)
    iv = get_random_bytes(8)
    cipher = DES.new(key, DES.MODE_CBC, iv=iv)
    ciphertext = cipher.encrypt(pad(plaintext, DES.block_size))
    return wrap_payload(ALGO_DES_CBC, iv + ciphertext)


def decrypt_bytes(data: bytes, passphrase: str) -> bytes:
    if len(data) < 16:
        raise ValueError("Invalid DES encrypted payload.")
    key = derive_key(passphrase, length=8)
    iv = data[:8]
    ciphertext = data[8:]
    cipher = DES.new(key, DES.MODE_CBC, iv=iv)
    return unpad(cipher.decrypt(ciphertext), DES.block_size)
