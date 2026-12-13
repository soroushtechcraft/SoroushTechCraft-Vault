"""High-level vault operations."""
from datetime import datetime,timezone
from .errors import EntryNotFoundError
from .models import Entry
from .storage import VaultStorage

class Vault:
    def __init__(self,storage:VaultStorage,password:str):
        self.storage,self._password=storage,password
        self._entries=[Entry.from_dict(x) for x in storage.load(password)]
    @classmethod
    def create(cls,storage:VaultStorage,password:str)->"Vault":
        storage.create(password)
        return cls(storage,password)
    def list_entries(self)->list[Entry]: return sorted(self._entries,key=lambda x:x.title.casefold())
    def search(self,query:str)->list[Entry]:
        q=query.casefold()
        return [e for e in self.list_entries() if q in " ".join((e.title,e.username,e.url,e.notes)).casefold()]
    def get(self,entry_id:str)->Entry:
        for e in self._entries:
            if e.id==entry_id: return e
        raise EntryNotFoundError("Entry not found.")
    def add(self,entry:Entry)->Entry:
        if any(e.title.casefold()==entry.title.casefold() for e in self._entries):
            raise ValueError("An entry with this title already exists.")
        self._entries.append(entry); self._save(); return entry
    def update(self,entry_id:str,**changes:str)->Entry:
        allowed={"title","username","password","url","notes","totp_secret"}
        if not changes or set(changes)-allowed: raise ValueError("Invalid update fields.")
        e=self.get(entry_id)
        for k,v in changes.items(): setattr(e,k,v)
        if not e.title.strip(): raise ValueError("Entry title must not be empty.")
        e.updated_at=datetime.now(timezone.utc).isoformat(); self._save(); return e
    def delete(self,entry_id:str)->None:
        self._entries.remove(self.get(entry_id)); self._save()
    def _save(self)->None: self.storage.save([e.to_dict() for e in self._entries],self._password)
