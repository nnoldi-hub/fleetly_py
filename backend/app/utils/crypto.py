"""
Utilitar pentru criptarea/decriptarea CNP-ului folosind Fernet (AES-128-CBC + HMAC).
Cheia se derivă din APP_SECRET_KEY — dacă cheia se schimbă, CNP-urile existente
nu mai pot fi decriptate, deci nu schimba cheia în producție.
"""

import base64
import hashlib

from cryptography.fernet import Fernet

from app.core.config import settings

_fernet: Fernet | None = None


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        # Derivăm o cheie Fernet de 32 bytes din APP_SECRET_KEY
        key_bytes = hashlib.sha256(settings.APP_SECRET_KEY.encode()).digest()
        key_b64 = base64.urlsafe_b64encode(key_bytes)
        _fernet = Fernet(key_b64)
    return _fernet


def encrypt_cnp(cnp: str) -> bytes:
    return _get_fernet().encrypt(cnp.encode())


def decrypt_cnp(encrypted: bytes) -> str:
    return _get_fernet().decrypt(encrypted).decode()
