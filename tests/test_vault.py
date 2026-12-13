import pytest
from vault.errors import EntryNotFoundError,InvalidPasswordError
from vault.models import Entry
from vault.storage import VaultStorage
from vault.vault import Vault
def test_crud_search(tmp_path):
    s=VaultStorage(tmp_path/"data.vault"); v=Vault.create(s,"a long master password")
    e=v.add(Entry(title="GitHub",username="alice",password="secret"))
    assert v.get(e.id).password=="secret" and len(v.search("ALICE"))==1
    v.update(e.id,password="changed"); assert v.get(e.id).password=="changed"
    v.delete(e.id)
    with pytest.raises(EntryNotFoundError): v.get(e.id)
def test_wrong_password(tmp_path):
    s=VaultStorage(tmp_path/"data.vault"); Vault.create(s,"right password")
    with pytest.raises(InvalidPasswordError): Vault(s,"wrong password")
def test_no_plaintext_at_rest(tmp_path):
    s=VaultStorage(tmp_path/"data.vault"); v=Vault.create(s,"master password")
    v.add(Entry(title="Example",username="test-user",password="very-secret-value"))
    raw=s.path.read_bytes()
    assert b"very-secret-value" not in raw and b"test-user" not in raw
