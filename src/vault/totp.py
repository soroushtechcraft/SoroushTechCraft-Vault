"""RFC 6238 TOTP generation."""
import base64,hashlib,hmac,struct,time
from urllib.parse import parse_qs,urlparse
def generate_totp(secret:str,*,timestamp:float|None=None,period:int=30,digits:int=6,algorithm:str="SHA1")->str:
    if period<1 or digits not in (6,7,8): raise ValueError("Invalid TOTP period or digit count.")
    normalized=secret.replace(" ","").upper()
    normalized+="="*((8-len(normalized)%8)%8)
    key=base64.b32decode(normalized,casefold=True)
    counter=int((time.time() if timestamp is None else timestamp)//period)
    digest=getattr(hashlib,algorithm.lower(),None)
    if digest is None: raise ValueError("Unsupported TOTP hash algorithm.")
    mac=hmac.new(key,struct.pack(">Q",counter),digest).digest()
    offset=mac[-1]&15
    binary=struct.unpack(">I",mac[offset:offset+4])[0]&0x7fffffff
    return str(binary%(10**digits)).zfill(digits)
def parse_otpauth_uri(uri:str)->dict:
    parsed=urlparse(uri)
    if parsed.scheme!="otpauth" or parsed.netloc!="totp": raise ValueError("Only TOTP URIs are supported.")
    p=parse_qs(parsed.query); secret=p.get("secret",[""])[0]
    if not secret: raise ValueError("TOTP URI is missing its secret.")
    return {"secret":secret,"issuer":p.get("issuer",[""])[0],"period":int(p.get("period",["30"])[0]),
            "digits":int(p.get("digits",["6"])[0]),"algorithm":p.get("algorithm",["SHA1"])[0].upper()}
