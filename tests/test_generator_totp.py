import pytest
from vault.generator import generate_password,generate_passphrase
from vault.totp import generate_totp,parse_otpauth_uri
def test_password(): 
    value=generate_password(32); assert len(value)==32 and any(c.isupper() for c in value) and any(c.isdigit() for c in value)
def test_passphrase(): assert len(generate_passphrase(5).split("-"))==5
def test_invalid_length():
    with pytest.raises(ValueError): generate_password(4)
def test_rfc6238_vector():
    assert generate_totp("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ",timestamp=59,digits=8)=="94287082"
def test_otpauth_parser():
    d=parse_otpauth_uri("otpauth://totp/Demo?secret=JBSWY3DPEHPK3PXP&issuer=Demo")
    assert d["secret"]=="JBSWY3DPEHPK3PXP" and d["period"]==30
