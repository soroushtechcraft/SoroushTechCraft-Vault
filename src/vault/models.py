"""Vault record model."""
from dataclasses import asdict,dataclass,field
from datetime import datetime,timezone
from typing import Any
from uuid import uuid4

@dataclass
class Entry:
    title:str
    username:str=""
    password:str=""
    url:str=""
    notes:str=""
    totp_secret:str=""
    id:str=field(default_factory=lambda:str(uuid4()))
    created_at:str=field(default_factory=lambda:datetime.now(timezone.utc).isoformat())
    updated_at:str=field(default_factory=lambda:datetime.now(timezone.utc).isoformat())
    def __post_init__(self):
        self.title=self.title.strip()
        if not self.title: raise ValueError("Entry title must not be empty.")
    def to_dict(self)->dict[str,Any]: return asdict(self)
    @classmethod
    def from_dict(cls,data:dict[str,Any])->"Entry":
        allowed={"title","username","password","url","notes","totp_secret","id","created_at","updated_at"}
        if not isinstance(data,dict) or set(data)-allowed: raise ValueError("Invalid entry fields.")
        return cls(**data)
