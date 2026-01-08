# utils/encryption.py
import base64, os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

BLOCK_SIZE = 16  # AES block size (128 bits)

def get_key():
    key = os.getenv("ENCRYPT_KEY")
    if not key:
        raise Exception("ENCRYPT_KEY not set in environment")
    # ensure 32 bytes (AES-256)
    return key.encode().ljust(32, b"0")[:32]

def encrypt_data(data: str) -> str:
    key = get_key()
    iv = os.urandom(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pad(data.encode(), BLOCK_SIZE))
    return base64.urlsafe_b64encode(iv + ct).decode()

def decrypt_data(enc: str) -> str:
    key = get_key()
    raw = base64.urlsafe_b64decode(enc.encode())
    iv, ct = raw[:16], raw[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), BLOCK_SIZE).decode()
