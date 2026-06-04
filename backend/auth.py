"""
Authentication module for AES Secure Vault.

This module stores user credentials in a local JSON file and validates
login credentials. It is simple by design and can be extended later.
"""
import hashlib
import json
from pathlib import Path
from typing import Dict, Tuple

CREDENTIALS_FILE = Path(__file__).parents[1] / "output" / "user_credentials.json"
CREDENTIALS_FILE.parent.mkdir(parents=True, exist_ok=True)


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _load_users() -> Dict[str, str]:
    if not CREDENTIALS_FILE.exists():
        return {}
    try:
        with open(CREDENTIALS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_users(users: Dict[str, str]) -> None:
    with open(CREDENTIALS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def authenticate(username: str, password: str) -> Tuple[bool, str]:
    if not username or not password:
        return False, "Username and password are required."

    users = _load_users()
    hashed = _hash_password(password)

    if username in users and users[username] == hashed:
        return True, "OK"

    return False, "Invalid username or password."


def register_user(username: str, password: str, confirm_password: str) -> Tuple[bool, str]:
    if not username or not password or not confirm_password:
        return False, "All fields are required."
    if password != confirm_password:
        return False, "Password and confirmation do not match."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    users = _load_users()
    if username in users:
        return False, "Username already exists. Please choose another."

    users[username] = _hash_password(password)
    _save_users(users)
    return True, "Registration successful. Please log in."
