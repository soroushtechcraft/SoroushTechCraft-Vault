"""Encrypted vault file persistence with atomic replacement."""
from __future__ import annotations
import json, os, tempfile
from pathlib import Path
from typing import Any
from .crypto import decrypt_payload, encrypt_payload
from .errors import VaultFormatError

class VaultStorage:
    def __init__(self,path: str|Path): self.path=Path(path).expanduser()
    def exists(self)->bool: return self.path.is_file()
    def create(self,password: str)->None:
        if self.path.exists(): raise FileExistsError(f"Vault already exists: {self.path}")
        self.save([],password)
    def load(self,password: str)->list[dict[str,Any]]:
        try:
            envelope=json.loads(self.path.read_text(encoding="utf-8"))
            data=json.loads(decrypt_payload(envelope,password).decode("utf-8"))
            if not isinstance(data,list) or not all(isinstance(x,dict) for x in data):
                raise VaultFormatError("Vault payload must be a list of records.")
            return data
        except VaultFormatError: raise
        except (OSError,json.JSONDecodeError,UnicodeError) as exc: raise VaultFormatError("Unable to read vault file.") from exc
    def save(self,entries: list[dict[str,Any]],password: str)->None:
        self.path.parent.mkdir(parents=True,exist_ok=True)
        payload=json.dumps(entries,ensure_ascii=False,separators=(",",":")).encode()
        encoded=json.dumps(encrypt_payload(payload,password),separators=(",",":"))
        fd,tmp=tempfile.mkstemp(prefix=f".{self.path.name}.",dir=self.path.parent)
        try:
            if os.name=="posix": os.fchmod(fd,0o600)
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                f.write(encoded); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,self.path)
        except Exception:
            try: os.unlink(tmp)
            except OSError: pass
            raise
