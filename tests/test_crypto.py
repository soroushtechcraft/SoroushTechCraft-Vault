import copy
import pytest
from vault.crypto import decrypt_payload,encrypt_payload
from vault.errors import InvalidPasswordError,VaultFormatError
def test_round_trip():
    data=b'{"token":"value"}'; assert decrypt_payload(encrypt_payload(data,"correct horse battery staple"),"correct horse battery staple")==data
def test_wrong_password():
    with pytest.raises(InvalidPasswordError): decrypt_payload(encrypt_payload(b"x","right password"),"wrong password")
def test_tampering():
    e=copy.deepcopy(encrypt_payload(b"secret","right password"))
    e["ciphertext"]=("A" if e["ciphertext"][0]!="A" else "B")+e["ciphertext"][1:]
    with pytest.raises((InvalidPasswordError,VaultFormatError)): decrypt_payload(e,"right password")
def test_kdf_bounds():
    e=encrypt_payload(b"x","right password"); e["header"]["kdf_params"]["memory_cost"]=999999999
    with pytest.raises(VaultFormatError): decrypt_payload(e,"right password")
