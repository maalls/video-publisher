"""Chiffrement au repos des jetons OAuth.
Fichier chiffre: {"enc": "fernet", "v": 1, "data": "<fernet token>"}; l'ancien clair reste lisible.
Cle: si ~/.config/shirokuro/keyserver.conf existe (ligne "user@hote[:port]"), la cle est lue sur ce serveur distant par SSH
(paire dediee, commande forcee cote serveur), mise en cache en memoire vive (/dev/shm, 0600, jamais sur disque).
Pendant la transition, l'ancienne cle locale (~/.config/shirokuro/token.key) sert encore a lire (pas a ecrire)."""
import json, os, subprocess, tempfile
from pathlib import Path
from cryptography.fernet import Fernet, MultiFernet, InvalidToken

CFG = Path.home() / ".config/shirokuro"
LOCAL = Path(os.environ.get("TOKVAULT_KEY", str(CFG / "token.key")))
CONF = CFG / "keyserver.conf"
SSHKEY = CFG / "keyfetch_ed25519"
CACHE = Path("/dev/shm/shirokuro-token-%d.key" % os.getuid())

def _remote_cfg():
    if os.environ.get("TOKVAULT_KEY") or not CONF.exists():
        return None
    return CONF.read_text().split()[0]

def _fetch(target):
    host, _, port = target.partition(":")
    cmd = ["ssh", "-i", str(SSHKEY), "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6",
           "-o", "StrictHostKeyChecking=yes", "-p", port or "22", host, "k"]
    last = None
    for _ in range(3):
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=20)
            k = r.stdout.strip()
            if r.returncode == 0 and len(k) == 44:
                Fernet(k)
                fd, tmp = tempfile.mkstemp(dir="/dev/shm", prefix=".tv-"); os.write(fd, k); os.close(fd); os.chmod(tmp, 0o600)
                os.replace(tmp, CACHE)
                return k
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError("cle de chiffrement injoignable (serveur distant)")

def _keys(refresh=False):
    t = _remote_cfg()
    ks = []
    if t:
        if CACHE.exists() and not refresh:
            ks.append(CACHE.read_bytes().strip())
        else:
            ks.append(_fetch(t))
    if LOCAL.exists():
        ks.append(LOCAL.read_bytes().strip())
    elif not t:
        CFG.mkdir(parents=True, exist_ok=True); os.chmod(CFG, 0o700)
        fd = os.open(LOCAL, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600); os.write(fd, Fernet.generate_key()); os.close(fd)
        ks.append(LOCAL.read_bytes().strip())
    return ks

def _decrypt(tok):
    for refresh in (False, True):
        try:
            return MultiFernet([Fernet(k) for k in _keys(refresh)]).decrypt(tok)
        except InvalidToken:
            if not _remote_cfg():
                raise
    raise InvalidToken()

def read_json(path):
    o = json.loads(Path(path).read_text())
    if isinstance(o, dict) and o.get("enc") == "fernet":
        return json.loads(_decrypt(o["data"].encode()))
    return o

def write_json(path, obj):
    data = Fernet(_keys()[0]).encrypt(json.dumps(obj).encode()).decode()  # ecrit toujours avec la 1re cle (distante si configuree)
    p = Path(path); tmp = p.with_name(p.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f: json.dump({"enc": "fernet", "v": 1, "data": data}, f)
    os.replace(tmp, p)

def is_encrypted(path):
    try: return json.loads(Path(path).read_text()).get("enc") == "fernet"
    except Exception: return False
