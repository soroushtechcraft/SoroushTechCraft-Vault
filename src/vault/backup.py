"""Encrypted vault backup and restore; no plaintext export."""
import json,os,shutil,tempfile
from pathlib import Path
from .errors import VaultFormatError
from .storage import VaultStorage
def export_encrypted(storage:VaultStorage,destination:str|Path)->Path:
    if not storage.exists(): raise FileNotFoundError(storage.path)
    target=Path(destination).expanduser(); target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(storage.path,target); return target
def restore_encrypted(source:str|Path,storage:VaultStorage)->None:
    origin=Path(source).expanduser()
    if not origin.is_file(): raise FileNotFoundError(origin)
    try:
        data=json.loads(origin.read_text(encoding="utf-8"))
        if not isinstance(data,dict) or not isinstance(data.get("header"),dict) or "ciphertext" not in data: raise ValueError
    except (OSError,UnicodeError,json.JSONDecodeError,ValueError) as exc:
        raise VaultFormatError("Backup is not a recognized encrypted vault.") from exc
    storage.path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=f".{storage.path.name}.",dir=storage.path.parent)
    try:
        with os.fdopen(fd,"wb") as out,origin.open("rb") as src:
            shutil.copyfileobj(src,out); out.flush(); os.fsync(out.fileno())
        os.replace(tmp,storage.path)
    except Exception:
        try: os.unlink(tmp)
        except OSError: pass
        raise
