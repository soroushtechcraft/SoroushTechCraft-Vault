"""Argon2id key derivation and AES-256-GCM authenticated encryption."""
from __future__ import annotations
import base64, json, os
from typing import Any
from argon2.low_level import Type, hash_secret_raw
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .errors import InvalidPasswordError, VaultFormatError

FORMAT_VERSION=1
SALT_BYTES=16
NONCE_BYTES=12
KEY_BYTES=32
DEFAULT_KDF={"time_cost":3,"memory_cost":65536,"parallelism":2}

def _aad(header: dict[str, Any]) -> bytes:
    return json.dumps(header,sort_keys=True,separators=(",",":")).encode()

def derive_key(password: str, salt: bytes, params: dict[str,int]) -> bytes:
    if not password: raise ValueError("Master password must not be empty.")
    if len(salt)!=SALT_BYTES: raise VaultFormatError("Invalid salt length.")
    t,m,p=(params.get(k) for k in ("time_cost","memory_cost","parallelism"))
    if not all(isinstance(v,int) and not isinstance(v,bool) for v in (t,m,p)):
        raise VaultFormatError("Invalid Argon2id parameters.")
    if not (1<=t<=10 and 8192<=m<=262144 and 1<=p<=8):
        raise VaultFormatError("Argon2id parameters exceed accepted bounds.")
    return hash_secret_raw(password.encode(),salt,time_cost=t,memory_cost=m,parallelism=p,
                           hash_len=KEY_BYTES,type=Type.ID)

def encrypt_payload(payload: bytes,password: str) -> dict[str,Any]:
    salt,nonce=os.urandom(SALT_BYTES),os.urandom(NONCE_BYTES)
    # Copy the parameters: the envelope must not expose the mutable module constant.
    kdf_params=DEFAULT_KDF.copy()
    header={"version":FORMAT_VERSION,"kdf":"argon2id","kdf_params":kdf_params,
            "cipher":"aes-256-gcm","salt":base64.b64encode(salt).decode(),
            "nonce":base64.b64encode(nonce).decode()}
    key=derive_key(password,salt,kdf_params)
    ciphertext=AESGCM(key).encrypt(nonce,payload,_aad(header))
    return {"header":header,"ciphertext":base64.b64encode(ciphertext).decode()}

def decrypt_payload(envelope: dict[str,Any],password: str) -> bytes:
    try:
        h=envelope["header"]
        if not isinstance(h,dict) or h.get("version")!=FORMAT_VERSION: raise VaultFormatError("Unsupported vault format.")
        if h.get("kdf")!="argon2id" or h.get("cipher")!="aes-256-gcm": raise VaultFormatError("Unsupported algorithms.")
        salt=base64.b64decode(h["salt"],validate=True)
        nonce=base64.b64decode(h["nonce"],validate=True)
        ciphertext=base64.b64decode(envelope["ciphertext"],validate=True)
        if len(nonce)!=NONCE_BYTES or len(ciphertext)<16: raise VaultFormatError("Invalid encrypted payload.")
        key=derive_key(password,salt,h["kdf_params"])
        return AESGCM(key).decrypt(nonce,ciphertext,_aad(h))
    except InvalidTag as exc: raise InvalidPasswordError("Wrong master password or damaged vault.") from exc
    except VaultFormatError: raise
    except (KeyError,TypeError,ValueError,UnicodeError) as exc: raise VaultFormatError("Malformed vault envelope.") from exc
