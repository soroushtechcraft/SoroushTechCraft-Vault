"""Cryptographically secure password and passphrase generation."""
import secrets,string
WORDS=("amber","anchor","apricot","atlas","bamboo","beacon","birch","breeze","cactus","candle",
"cedar","cobalt","comet","coral","crystal","delta","dune","ember","falcon","fern","fjord","forest",
"galaxy","harbor","hazel","indigo","island","jasmine","jungle","kernel","lantern","lemon","lotus",
"maple","meadow","meteor","midnight","nectar","nebula","oasis","ocean","olive","onyx","orchid",
"otter","pebble","phoenix","pine","planet","quartz","raven","river","saffron","shadow","silver",
"spruce","summit","thunder","timber","velvet","willow","winter","zephyr")
def generate_password(length:int=20,*,upper:bool=True,lower:bool=True,digits:bool=True,symbols:bool=True)->str:
    if not 8<=length<=128: raise ValueError("Length must be between 8 and 128.")
    groups=[]
    if upper: groups.append(string.ascii_uppercase)
    if lower: groups.append(string.ascii_lowercase)
    if digits: groups.append(string.digits)
    if symbols: groups.append("!@#$%^&*()-_=+[]{}:,.?")
    if not groups: raise ValueError("Select at least one character group.")
    if length<len(groups): raise ValueError("Length too short for selected groups.")
    chars=[secrets.choice(g) for g in groups]; alphabet="".join(groups)
    chars.extend(secrets.choice(alphabet) for _ in range(length-len(chars)))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)
def generate_passphrase(words:int=5,separator:str="-")->str:
    if not 4<=words<=10: raise ValueError("Word count must be between 4 and 10.")
    if len(separator)>4: raise ValueError("Separator too long.")
    return separator.join(secrets.choice(WORDS) for _ in range(words))
