"""Command-line interface."""
import argparse,getpass,json,sys
from pathlib import Path
from .backup import export_encrypted,restore_encrypted
from .errors import VaultError
from .generator import generate_password,generate_passphrase
from .models import Entry
from .storage import VaultStorage
from .totp import generate_totp
from .vault import Vault
DEFAULT_PATH=Path.home()/".soroushtechcraft-vault"/"vault.json"
def _password(confirm=False):
    value=getpass.getpass("Master password: ")
    if confirm and value!=getpass.getpass("Confirm master password: "): raise ValueError("Passwords do not match.")
    return value
def build_parser():
    p=argparse.ArgumentParser(prog="stc-vault",description="Encrypted local password vault")
    p.add_argument("--file",type=Path,default=DEFAULT_PATH)
    s=p.add_subparsers(dest="command",required=True)
    s.add_parser("init"); s.add_parser("add"); s.add_parser("list")
    q=s.add_parser("search"); q.add_argument("query")
    q=s.add_parser("show"); q.add_argument("id")
    q=s.add_parser("delete"); q.add_argument("id")
    q=s.add_parser("generate"); q.add_argument("--length",type=int,default=24); q.add_argument("--passphrase",action="store_true")
    q=s.add_parser("backup"); q.add_argument("destination",type=Path)
    q=s.add_parser("restore"); q.add_argument("source",type=Path)
    q=s.add_parser("totp"); q.add_argument("id")
    return p
def main():
    a=build_parser().parse_args(); storage=VaultStorage(a.file)
    try:
        if a.command=="init":
            Vault.create(storage,_password(True)); print(f"Vault created: {storage.path}"); return
        if a.command=="generate":
            print(generate_passphrase() if a.passphrase else generate_password(a.length)); return
        if a.command=="restore":
            restore_encrypted(a.source,storage); print("Encrypted backup restored."); return
        if a.command=="backup":
            export_encrypted(storage,a.destination); print(f"Encrypted backup written: {a.destination}"); return
        vault=Vault(storage,_password())
        if a.command=="add":
            e=Entry(title=input("Title: ").strip(),username=input("Username: ").strip(),
              password=getpass.getpass("Entry password (hidden): "),url=input("URL: ").strip(),
              notes=input("Notes: ").strip(),totp_secret=getpass.getpass("TOTP secret (optional, hidden): ").strip())
            vault.add(e); print(f"Added entry: {e.id}")
        elif a.command=="list":
            for e in vault.list_entries(): print(f"{e.id}\t{e.title}")
        elif a.command=="search":
            for e in vault.search(a.query): print(f"{e.id}\t{e.title}")
        elif a.command=="show":
            print(json.dumps(vault.get(a.id).to_dict(),ensure_ascii=False,indent=2))
        elif a.command=="delete":
            vault.delete(a.id); print("Entry deleted.")
        elif a.command=="totp":
            e=vault.get(a.id)
            if not e.totp_secret: raise ValueError("Entry has no TOTP secret.")
            print(generate_totp(e.totp_secret))
    except (VaultError,ValueError,OSError,FileExistsError) as exc:
        print(f"Error: {exc}",file=sys.stderr); raise SystemExit(1) from exc
if __name__=="__main__": main()
