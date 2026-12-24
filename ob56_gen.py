import os, time, base64, random, json, codecs, signal, threading, requests, hmac, hashlib, re, sys, struct, socket, urllib3, string
from datetime import datetime
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ex = False
sc = 0
failed = 0

aj = "accounts.json"
at = "accs.txt"
aa = {}

save_queue = []
save_lock = threading.Lock()
BATCH_SIZE = 10
REST_TIME = 2

bio = "[b][c]Yazan Gen"

rl = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "VN": "vi", "TW": "zh", "CIS": "ru", "TH": "th",
    "EU": "en", "US": "en", "SAC": "es", "LK": "en", "BR": "pt"
}

def gen_pw():
    suffix = "".join(random.choices(string.ascii_letters + string.digits, k=25))
    return f"{suffix}"

def gn(prefix):
    clean_pfx = (prefix).strip().rstrip("_")
    suffix = ''.join(random.choices(string.ascii_letters, k=5))
    return f"{clean_pfx}ㅤ{suffix}"

def le():
    global aa
    if os.path.exists(aj):
        try:
            with open(aj, "r", encoding="utf-8") as f:
                aa = json.load(f)
        except Exception:
            aa = {}

def sa(uid, pw, nm, gid, rg):
    global aa
    try:
        aa[str(uid)] = pw
        tmp = aj + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(aa, f, indent=2)
        if os.path.exists(aj):
            os.replace(tmp, aj)
        else:
            os.rename(tmp, aj)
        with open(at, "a", encoding="utf-8") as f:
            f.write(f"{uid}|{pw}|{nm}|{gid}|{rg}\n")
    except Exception:
        pass

def _enc(h):
    d = bytes.fromhex(h)
    n = 16 - len(d) % 16
    d = d + bytes([n]) * n
    c = Cipher(algorithms.AES(bytes([52, 62, 33, 63, 68, 77, 70, 42, 52, 85, 43, 58, 84, 36, 46, 52])),
               modes.CBC(bytes([116, 114, 117, 49, 42, 101, 78, 33, 116, 73, 67, 46, 98, 125, 106, 126])),
               backend=default_backend()).encryptor()
    return (c.update(d) + c.finalize()).hex()

def _pk(d):
    n = 16 - len(d) % 16
    return d + bytes([n]) * n

def _vi(n):
    r = []
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        r.append(b)
        if not n: break
    return bytes(r)

def _pf(k, v):
    if isinstance(v, bool): return _vi((k << 3) | 0) + _vi(1 if v else 0)
    if isinstance(v, int): return _vi((k << 3) | 0) + _vi(v)
    if isinstance(v, str):
        e = v.encode(); return _vi((k << 3) | 2) + _vi(len(e)) + e
    if isinstance(v, (bytes, bytearray)):
        e = bytes(v); return _vi((k << 3) | 2) + _vi(len(e)) + e
    return b""

def _bp(f): return b"".join(_pf(k, v) for k, v in f.items())

def _rv(b, o):
    v = 0; s = 0
    while o < len(b):
        x = b[o]; o += 1; v |= (x & 0x7f) << s
        if not (x & 0x80): break
        s += 7
    return v, o

def _parse(b):
    o = 0; out = {}
    while o < len(b):
        t, o = _rv(b, o); f, w = t >> 3, t & 7
        if w == 0: v, o = _rv(b, o)
        elif w == 2:
            l, o = _rv(b, o); v = b[o:o+l]; o += l
        elif w == 5: v = b[o:o+4]; o += 4
        elif w == 1: v = b[o:o+8]; o += 8
        else: break
        out.setdefault(f, []).append(v)
    return out

def _gv(f, n):
    v = f.get(n)
    if v is None: return None
    if isinstance(v, list): v = v[0]
    return v

def _dec(rb):
    if not rb: return None
    body = rb
    if len(rb) > 64:
        try:
            if 8 in _parse(rb): body = rb
            elif 8 in _parse(rb[64:]): body = rb[64:]
            else: body = rb[64:]
        except: body = rb[64:]
    try: f = _parse(body)
    except: return None
    jb = _gv(f, 8); ub = _gv(f, 10); ts = _gv(f, 21); kb = _gv(f, 22); ib = _gv(f, 23); acct = _gv(f, 1)
    if not isinstance(kb, bytes) or not isinstance(ib, bytes): return None
    tx = lambda v: v.decode("utf-8","ignore") if isinstance(v, bytes) else (str(v) if v is not None else "")
    return {"jwt": tx(jb), "url": tx(ub), "ts": ts if isinstance(ts, int) else None,
            "key": kb, "iv": ib, "account_uid": acct if isinstance(acct, int) else None}

def _hdr(jwt=None):
    return {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "identity",
            "X-GA-SV": str(int(time.time())),
            "Authorization": "Bearer " + jwt if jwt else "Bearer",
            "X-GA": "v1 1", "ReleaseVersion": "OB56",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
            "Host": "loginbp.ppmainecoonghj.com"}

def _fields(at, oid, lang):
    return {
        3: time.strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire",
        5: 1,
        7: "1.135.3",
        8: "Android OS 9 / API-28 (PQ3A.190605.09022056/3793265)",
        9: "Handheld",
        10: "Verizon",
        11: "WIFI",
        12: 1280,
        13: 720,
        14: "240",
        15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 4",
        16: 7971,
        17: "Adreno (TM) 750",
        18: "OpenGL ES 3.1 v1",
        19: "Google|" + hashlib.md5(str(random.random()).encode()).hexdigest(),
        20: f"{random.randint(103,223)}.{random.randint(10,250)}.{random.randint(10,250)}.{random.randint(10,250)}",
        21: lang or "ar",
        22: oid,
        23: "4",
        24: "Handheld",
        25: "Xiaomi 2210132C",
        26: "ME",
        29: at,
        30: 1,
        41: "Verizon",
        42: "WIFI",
        57: "7428b253defc164018c604a1ebbfebdf",
        60: 51606,
        61: 48000,
        62: 2519,
        63: 726,
        64: 24030,
        65: 28234,
        66: 50282,
        67: 51606,
        73: 2,
        74: "/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/lib/arm64",
        76: 1,
        77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/base.apk",
        78: 3,
        79: 2,
        81: "64",
        83: "2019121489",
        85: 3,
        86: "OpenGLES2",
        87: 4095,
        88: 4,
        92: 7210,
        93: "android",
        94: "KqsHT60SZJ2vbUIUIKXlL1vAhOPCowY+c96F3FQ1xVV6FLAULrqvG8rcurMU2tygUYH9ae+rcUYyH9rNoJ/pdHo7KP0=",
        95: 21111207,
        96: '{"cur_rate":null,"support_etc2":false}',
        97: 1,
        99: "4",
        100: "4",
        102: bytes.fromhex("42501612005d5e004a570f445e07160e4a6e0f020f5d0f7d5c0f7c0b535d6d0f0262"),
        104: 43321,
        105: 1,
        106: "https://dl.ak.freefiremobile.com/live/ABHotUpdates/|https://core-ak.freefiremobile.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
        107: "1.108e74e66cea27d2",
        108: bytes.fromhex("47475245010101007a020000cff8833a5bee5906e5491c638e6fa114a744e3e5e131eac82310a768847fb8358a817489c1945625a1344568c754ead36f88f25313b5749eecaaaa3a81f91d6bf2efab57aec61f459261933d46ac0835f156906845d2bf0a36bc2dcbfaecd52f398451f027a960103c56929296c279bb428a2fb877d51a453853da6dae08a5cf7177ff990b78adcf8e13e4ec37ba9d6573f3fcbb33f24c455cdf062fec3ff9c2f920dbec40bd27f1703dbf258c6a335cfcc6a1da0ea6d8f1398c3c30cb71664fda515b81ea574bd5e9d17e0f4893a1fcbc9ad0397476ae29c6181d6bdaaef5139dda6120f23ba15654edbbf9b656ad8892debe8e2ca14be60c59ef8e02af8521c3fc7b6ca72be69a0124992a6149ce372031053a0de911d0b69fdab5eb3111e7bca4214ec70c770dce025496730de0e0674e3a9574872596193b399aa4ac78a77ba91499bb9eddd50d5bb76b74ed9bb34ffddfad145caa8c627e09b1b9845c71a38bc4b8551d706a8bcb7906a1db46a8e28b93110e64aafe19c65fca22871b347a1bb1274ef34aa3dca5a13538039969970023565968470f021627f84062e8d6a86a527fd61e8bf0e5fe6a76a06bf338f4369ab0ebe1f1968d814ced7504ccc7fe6af86bb1eb3a2e243ededc38d72b41b414c398500d3132147b991c589cd1096b1d3d777c2cfae8076f044e1812cdfc645af4eeacaa57ebc8636ae5390c52b7206754ed5674b94cdf124878f56682cfc10b4c9c2695a74afb63a47b106ad76688cf936554d9dca3bcf20da3c5f52842dc7449c32c4323bb748753eb5839303c482e3b25471ab4f75c507354a478f1f0c6cab601d4e63653c5bc756dd5cd687d47b0825bda0b728faef36a9db60cd2e8e2dfe001a94fc5f7773117c13ca7d97ea3578ef3933ce6db8f5394665aebebd4ea34b7e009744519255da18e0e8c11cd3e54")
    }

def _login(at, oid, lang):
    try:
        pl = bytes.fromhex(_enc(_bp(_fields(at, oid, lang)).hex()))
        r = requests.post("https://loginbp.ppmainecoonghj.com/MajorLogin",
                          headers=_hdr(), data=pl, verify=False, timeout=15)
        if r.status_code != 200: return None
        a = _dec(r.content)
        if not a or not a["jwt"]: return None
        base = a["url"] or "https://clientbp.ppmainecoonghj.com"
        if not base.startswith("http"): base = "https://" + base
        base = base.rstrip("/")
        ld = None
        for h in [base, "https://clientbp.ppmainecoonghj.com"]:
            try:
                rr = requests.post(h + "/GetLoginData", headers=_hdr(a["jwt"]),
                                   data=pl, verify=False, timeout=15)
                if rr.status_code == 200 and rr.content:
                    ld = rr.content; base = h; break
            except Exception: continue
        if not ld: return None
        return {**a, "url": base, "login_data": ld, "payload": pl}
    except Exception: return None

def _bld(uid, jwt, ts, key, iv, mode="online"):
    ah = f"{int(uid):x}"
    if len(ah) > 16: return None
    ah = ah.zfill(16)
    enc = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).encryptor()
    enc = (enc.update(_pk(jwt.encode())) + enc.finalize()).hex()
    th = f"{int(ts):x}"
    if len(th) % 2: th = "0" + th
    tsz = f"{len(enc)//2:02x}"
    pd = "00000" if mode == "chat" else "0000000000000"
    return f"9015{ah}{th}{pd}{tsz}{enc}"

def _sock_tune(s):
    s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    try:
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 30)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 10)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 3)
    except Exception: pass

def _sess(host, port, state, uid, jwt, ts, key, iv, mode, tag):
    s = None; start = time.time()
    try:
        s = socket.create_connection((host, int(port)), timeout=15)
        s.settimeout(20); _sock_tune(s)
        ah = _bld(uid, jwt, ts, key, iv, mode)
        if not ah: return 0
        s.sendall(bytes.fromhex(ah))
        state["ready"] = True
        if tag == "ChaT": state["online"] = True
        else: state["online2"] = True
        last = time.time(); s.settimeout(3.0)
        while True:
            now = time.time()
            if now - last > 60.0: return now - start
            if now - last > 15.0:
                try:
                    s.sendall(bytes.fromhex(_bld(uid, jwt, ts, key, iv, mode))); last = time.time()
                except Exception: return time.time() - start
            try:
                data = s.recv(9999)
                if not data: return time.time() - start
                last = time.time()
            except socket.timeout: continue
            except (ConnectionResetError, ConnectionAbortedError, OSError): return time.time() - start
    except Exception: return time.time() - start
    finally:
        if tag == "ChaT": state["online"] = False
        else: state["online2"] = False
        state["ready"] = False
        try:
            if s: s.close()
        except: pass

def _chat(host, port, state, uid, jwt, ts, key, iv):
    while not ex:
        _sess(host, port, state, uid, jwt, ts, key, iv, "online", "ChaT")
        time.sleep(1.0)

def _online(host2, port2, state, uid, jwt, ts, key, iv):
    while not ex:
        _sess(host2, port2, state, uid, jwt, ts, key, iv, "chat", "OnLinE")
        time.sleep(1.0)

def _start(uid, ip, port, ip2, port2, jwt, ts, key, iv, state, stop):
    def _sp():
        t1 = threading.Thread(target=_chat, args=(ip, port, state, uid, jwt, ts, key, iv), daemon=True)
        t2 = threading.Thread(target=_online, args=(ip2, port2, state, uid, jwt, ts, key, iv), daemon=True)
        t1.start()
        t0 = time.time()
        while not state.get("ready") and time.time() - t0 < 20:
            if stop[0]: return None, None
            time.sleep(0.1)
        time.sleep(0.5); t2.start()
        return t1, t2
    t1, t2 = _sp()
    if not t1: return
    while not stop[0]:
        if not t1.is_alive() or not t2.is_alive():
            state["ready"] = False; state["online"] = False; state["online2"] = False
            t1, t2 = _sp()
            if not t1: return
        time.sleep(2)

def _update_bio(jwt, bio_url, max_retries=4):
    for attempt in range(max_retries):
        try:
            bio_headers = {
                "Expect": "100-continue",
                "X-Unity-Version": "2018.4.11f1",
                "X-GA": "v1 1",
                "ReleaseVersion": "OB56",
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
                "Connection": "Keep-Alive",
                "Accept-Encoding": "gzip",
                "Authorization": f"Bearer {jwt}",
            }
            fields = {2: 17, 5: {}, 6: {}, 8: bio, 9: 1, 11: {}, 12: {}}
            enc = bytes.fromhex(_enc(_bp(fields).hex()))
            r = requests.post(bio_url, headers=bio_headers, data=enc, verify=False, timeout=12)
            if r.status_code == 200:
                return True
            time.sleep(random.uniform(0.3, 0.9) * (attempt + 1))
        except Exception:
            time.sleep(random.uniform(0.2, 0.7) * (attempt + 1))
    return False

def zbiii(region, prefix, base_pw, stop):
    for att in range(5):
        if stop[0]: return None
        try:
            s = requests.Session()
            pw = base_pw if base_pw else gen_pw()

            pr = json.dumps({"app_id": 100067, "client_type": 2, "password": pw, "source": 2},
                            separators=(",", ":"))
            sig = hmac.new("2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3".encode(),
                           pr.encode(), hashlib.sha256).hexdigest()
            hr = {"User-Agent": "GarenaMSDK/4.0.42(Redmi 2404ARN45A ;Android 13;en;IN;app 2.132.0 2019118721;)",
                  "Accept": "application/json", "Authorization": "Signature %s" % sig,
                  "Content-Type": "application/json; charset=utf-8",
                  "Host": "100067.connect.garena.com"}
            rr = s.post("https://100067.connect.garena.com/api/v2/oauth/guest:register",
                        headers=hr, data=pr, timeout=12, verify=False)
            if rr.status_code != 200:
                if rr.status_code == 429: time.sleep(2 ** att)
                continue
            rj = rr.json()
            if rj.get("code") != 0: continue
            uid = rj["data"]["uid"]

            pt = {
                "uid": str(uid),
                "password": pw,
                "response_type": "token",
                "client_type": "2",
                "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
                "client_id": str(100067),
            }
            ht = {"User-Agent": "GarenaMSDK/4.0.42(Redmi 2404ARN45A ;Android 13;en;IN;app 2.132.0 2019118721;)",
                  "Accept": "application/json", "Accept-Encoding": "gzip",
                  "Connection": "Keep-Alive"}
            rt = s.post("https://100067.connect.garena.com/oauth/guest/token/grant",
                        headers=ht, data=pt, timeout=20, verify=False)
            if rt.status_code != 200: continue
            tj = rt.json()
            at = tj.get("access_token"); oid = tj.get("open_id")
            if not at or not oid: continue

            ks = [48,48,48,50,48,49,55,48,48,48,48,48,50,48,49,55,48,48,48,48,48,50,48,49,55,48,48,48,48,48,50,48]
            fld = bytes((ord(oid[i]) ^ ks[i % len(ks)]) for i in range(len(oid)))

            name = gn(prefix)
            lang = rl.get(region.upper(), "ar")

            pd = _bp({1: name, 2: at, 3: oid, 5: 102000007, 6: 4, 7: 1, 13: 1, 14: fld,
                      15: lang, 16: 2, 20: "1.135.3", 21: 1,
                      22: bytes.fromhex("474752450101010062020000a78910bd098e3ff2e4345d59a31db114ea088f37e32e65212ff96621793d9eb78720d0bf2ac95176569765247ada5eb01376b3b9931794a4946d76ef8890779f3f2129317e6e1cb2fdcf7b06247cea343b8d4f167eff85a2e1dfe99b4583a7e1a155dbe7f7f85cff3b223eb77222ec1228f3ee1ef6ce7f8ca24b00a554e497328812f8df74c82d519ae3e3ceab436eb145e8a517089a7cef6a4efb22214b2a4b19989b74807584afe5e52825e7ac60e19a596a9bf02d961de6a0ed2515ec6023fdb7684d9464b97b21c527ce61b6bee4ef30d20a1fa33a996952d44d44e44f2f86c768aaf2a7808ad60f91048dca0207961ba7c2555c48341b30190debc775edb2cee244cf51fca3760ce4388be2db45e80b813b5beb9c784007b7762d7a1e428affc8a3a4cd76cbaef648a274297fde33233dccd3f272cb77f39a1affe0365a24954111f768f720e77535af024bea2b2726c3bac992374755c3deacf09235e6865d456e651680d115a751a797225eaacdf9a513cf104526e1a32e5296e111a33ae581a63850837921df8489adfd41ea895b7cf3f5b2e45d538a6e4f032f590ccbb7daf5fa9c50adadee07996614c3f957bda349e6c484fdf55970d1943ad7955a76671298b6d98b636b69ebde6bc94dbd93ac3393a6ae230130445b2d744189167854a5617be2393e7d8fbb5719a1b47541ba466167e3e05a6c244f1301ee2035acf94dffc8adbde747d5cd85e35ead3acc372a59c4220e54bf63f9d80485f3de2518495c1d0f78c911d2da595911fd2a1989cf17cf3ded5f6c92dea64d675c555c11df92d6c517ca5d0d61a8962f43f76ec7e87596c8325ebf9ab0f8e6d2eca33c511ceac6980906ebd68c478665591dcecf788ec6ef34cfbe3fcc279c6147c5bf91cd43cdc9704236")})
            ep = bytes.fromhex(_enc(pd.hex()))
            s.post("https://loginbp.ppmainecoonghj.com/MajorRegister", headers=_hdr(), data=ep, verify=False, timeout=12)

            lr = _login(at, oid, lang)
            if not lr or not lr.get("jwt") or not lr.get("ts"): continue

            client_url = lr.get("url") or "https://clientbp.ppmainecoonghj.com"
            bio_url = f"{client_url.rstrip('/')}/UpdateSocialBasicInfo"
            _update_bio(lr["jwt"], bio_url)

            gl = _parse(lr["login_data"])
            fa = _gv(gl, 14); ia = _gv(gl, 32)
            if not fa or not ia: continue
            try:
                fa = fa.decode() if isinstance(fa, bytes) else fa
                ia = ia.decode() if isinstance(ia, bytes) else ia
                ip, port = fa.split(":"); ip2, port2 = ia.split(":")
            except: continue
            aid = lr.get("account_uid") or 0
            st = {"online": False, "online2": False, "ready": False}
            sd = [False]
            th = threading.Thread(target=_start, args=(aid, ip, port, ip2, port2, lr["jwt"], lr["ts"], lr["key"], lr["iv"], st, sd), daemon=True)
            th.start()
            t0 = time.time()
            while not st.get("ready") and time.time() - t0 < 25:
                if stop[0]: sd[0] = True; return None
                time.sleep(0.1)
            if not st.get("ready"): sd[0] = True; continue
            return {"name": name, "uid": uid, "password": pw, "access_token": at,
                    "status": "ok", "account_id": str(aid), "state": st, "stop": sd,
                    "region": region}
        except Exception: pass
        time.sleep(0.3)
    return None

def _flush_batch(batch, stop):
    global ex
    if not batch:
        return
    for acc in batch:
        sa(acc["uid"], acc["password"], acc["name"],
           acc["account_id"], acc.get("region", "ME"))
    for acc in batch:
        try:
            if acc.get("stop"):
                acc["stop"][0] = True
        except Exception:
            pass
    if stop[0] or ex:
        return
    t0 = time.time()
    while time.time() - t0 < REST_TIME:
        if stop[0] or ex:
            return
        time.sleep(0.2)

def wk(region, prefix, target, stop, st):
    global sc, failed, save_queue
    while not ex:
        if sc >= target: break
        acc = zbiii(region, prefix, "", stop)
        if acc:
            with save_lock:
                sc += 1
                n = sc
                save_queue.append(acc)
            print(f" - Uid => {acc['uid']} | Pw => {acc['password']} | Name => {acc['name']}| Game Id => {acc['account_id']}| \033[97mGen => {n}")
            with save_lock:
                should_flush = (len(save_queue) >= BATCH_SIZE) or (sc >= target)
                batch_to_save = save_queue[:] if should_flush else []
                if should_flush:
                    save_queue.clear()
            if should_flush and batch_to_save:
                _flush_batch(batch_to_save, stop)
        else:
            with save_lock:
                failed += 1
        time.sleep(random.uniform(0.1, 0.3))

def main():
    global sc, failed

    try:
        from cfonts import render
        print(render('YAZAN', colors=['white', 'red'], align='center'))
    except Exception:
        print("\n\t\tYAZAN\n")

    le()

    region = input(" - Region : ").upper().strip()
    if not region:
        region = "ME"
    prefix = input(" - Name : ").strip() or "name"
    try:
        target = int(input(" - Count : ").strip() or "1")
    except ValueError:
        return

    st = time.time()

    WORKER_COUNT = 66
    W = WORKER_COUNT
    if target < W:
        W = max(1, target)

    stop = [False]

    def _sig(s=None, f=None):
        global ex
        ex = True
        stop[0] = True
        sys.exit(0)
    signal.signal(signal.SIGINT, _sig)
    signal.signal(signal.SIGTERM, _sig)

    threads = []
    for i in range(W):
        t = threading.Thread(target=wk, args=(region, prefix, target, stop, st), daemon=True)
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    e = time.time() - st
    print(f"\nCount => {sc} | Time => {int(e//60)}m {int(e%60)}s\033[0m")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass