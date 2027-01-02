"""Tester offline katalog konektor: kontrak dokumentasi, simulasi request,
validasi respons, keamanan, dan mutation testing. Tanpa jaringan, tanpa key asli.

Gate jujur: lulus di sini berarti panduan integrasi konsisten dan contoh kode
berperilaku aman terhadap respons simulasi. BUKAN bukti 55 layanan berfungsi
dengan akun/key pengguna.
"""
import ast, copy, io, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from contextlib import redirect_stdout
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build as b

DUMMY = "DUMMY-SECRET-DO-NOT-PRINT-12345"
HOST_RE = re.compile(r"^[a-z0-9.-]+\.[a-z]{2,}$")
TEST_RE = re.compile(r"^(GET|POST)\s+(/\S+)")
SECRET_LITERAL = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|xox[bap]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})")

def env_names(code):
    tree = ast.parse(code)
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Attribute) \
           and n.value.attr == "environ" and isinstance(n.slice, ast.Constant):
            names.add(n.slice.value)
    return names

def contract_failures(x):
    f = []
    if "\u2014" in json.dumps(x, ensure_ascii=False): f.append("em dash di data publik")
    if SECRET_LITERAL.search(json.dumps(x)): f.append("literal mirip secret di data")
    u = urllib.parse.urlparse(x["docs"])
    if u.scheme != "https" or not u.netloc or u.username or u.password:
        f.append("docs bukan https bersih")
    if not x["reviewOnly"]:
        if not TEST_RE.match(x["test"]) and "MCP" not in x["test"]: f.append("test bukan metode+path konkret")
        host = x["testHost"]
        if " " not in host and not HOST_RE.match(host): f.append(f"testHost tidak valid: {host}")
    for label, p in (("Muse", x["promptMuse"]), ("netral", x["promptNeutral"]), ("Instinct", x["promptInstinct"])):
        if x["reviewOnly"]:
            if "jangan buat helper" not in p.lower() and "tinjau" not in p.lower():
                f.append(f"prompt {label} reviewOnly tanpa larangan helper")
            continue
        if x["test"] not in p: f.append(f"prompt {label} tidak memuat test persis")
        if x["docs"] not in p: f.append(f"prompt {label} tidak memuat docs")
        if "baca saja" not in p.lower(): f.append(f"prompt {label} tanpa tes baca saja")
    if "Settings > Connectors" not in x["promptMuse"]: f.append("prompt Muse tanpa cek resmi")
    if "Muse" in x["promptNeutral"] or "Settings > Connectors" in x["promptNeutral"]:
        f.append("prompt netral masih merujuk Muse")
    if "Instinct" not in x["promptInstinct"] or "Catatan Instinct:" not in x["promptInstinct"]:
        f.append("prompt Instinct tanpa identitas atau catatan")
    if "Settings > Connectors" in x["promptInstinct"]:
        f.append("prompt Instinct masih merujuk Muse")
    if "\u2013" in x["promptInstinct"]:
        f.append("en dash di prompt Instinct")
    instinct_lower = x["promptInstinct"].lower()
    for phrase in ("environment variable", "secret manager", "runtime"):
        if phrase in instinct_lower:
            f.append(f"frasa {phrase} di prompt Instinct")
    if not x["keyless"] and not x["reviewOnly"]:
        if "secret manager" not in x["promptNeutral"]: f.append("prompt netral tanpa secret manager")
        if x["id"] not in b.INSTINCT_OFFICIAL and "Jangan pernah meminta key" not in x["promptInstinct"]:
            f.append("prompt Instinct berkunci tanpa larangan key di chat")
        if "isian aman" not in x["promptMuse"]: f.append("prompt Muse tanpa isian aman")
    if x["signed"] and x["codeExample"]: f.append("signed tidak boleh contoh kode karangan")
    if x["reviewOnly"] and x["codeExample"]: f.append("reviewOnly tidak boleh contoh kode")
    if x["codeExample"] and x["codeExample"] not in x["promptNeutral"]:
        f.append("contoh kode tidak tertanam di prompt netral")
    return f

def code_static_failures(x):
    code = x["codeExample"]
    if not code: return []
    f = []
    tree = ast.parse(code)
    banned = {"eval", "exec", "compile", "__import__", "input"}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in banned:
            f.append(f"panggilan terlarang {n.func.id}")
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]
            if any(m.split(".")[0] in {"subprocess", "socket", "shutil", "pty"} for m in mods):
                f.append("import berbahaya")
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print":
            src = ast.get_source_segment(code, n) or ""
            if "environ" in src or "API_KEY" in src or "TOKEN" in src:
                f.append("print berpotensi membocorkan secret")
    if "timeout=" not in code: f.append("tanpa timeout")
    if "NoRedirect" not in code: f.append("redirect kredensial tidak ditolak")
    if "http://" in code: f.append("URL http polos di kode")
    if SECRET_LITERAL.search(code): f.append("secret hardcoded")
    return f

class FakeResp:
    def __init__(self, payload): self.payload = payload; self.status = 200
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self, *a): return self.payload

def simulate(x, scenario):
    """Jalankan contoh kode dengan opener palsu. Kembalikan (failures, request)."""
    code = x["codeExample"]
    captured = {}
    real_build = urllib.request.build_opener
    def fake_build(*handlers):
        captured["handlers"] = handlers
        class Opener:
            def open(self, req, timeout=None):
                captured["req"] = req; captured["timeout"] = timeout
                if scenario == "ok": return FakeResp(b'{"ok": true, "status": true, "device_status": "connect", "success": true, "result": {"status": "active"}, "data": {"viewer": {"id": "1"}}, "items": [1]}') if x["id"] != "upstash-redis" else FakeResp(b'{"result": "PONG"}')
                if scenario == "list": return FakeResp(b'[1,2,3]')
                if scenario == "auth":
                    raise urllib.error.HTTPError(req.full_url, 401, "no", {}, io.BytesIO(b"{}"))
                if scenario == "badjson": return FakeResp(b'not-json{')
                if scenario == "redirect": raise RuntimeError("redirect ditolak, verifikasi host")
                raise AssertionError(scenario)
        return Opener()
    env = {}
    for name in env_names(code):
        if name.endswith("BASE_URL"):
            env[name] = "https://demo.upstash.io" if x["id"] == "upstash-redis" else "https://instance.example.invalid"
        elif name.endswith("EXPECTED_HOST"):
            env[name] = "demo.upstash.io" if x["id"] == "upstash-redis" else "instance.example.invalid"
        elif name == "TELEGRAM_BOT_API_KEY": env[name] = "123:" + DUMMY
        elif name == "WABLAS_API_KEY": env[name] = DUMMY + ".secret"
        elif name == "STRIPE_API_KEY": env[name] = "rk_test_" + DUMMY
        elif name == "BITESHIP_API_KEY": env[name] = "biteship_test." + DUMMY
        elif name == "POSTHOG_REGION": env[name] = "us"
        elif name.endswith("PHONE_NUMBER_ID"): env[name] = "12345"
        elif name.endswith("ORDER_ID"): env[name] = "order-1"
        else: env[name] = DUMMY
    old_env = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    urllib.request.build_opener = fake_build
    out = io.StringIO(); failures = []
    try:
        with redirect_stdout(out):
            exec(compile(code, x["id"], "exec"), {"__name__": "__main__"})
    except SystemExit:
        pass  # kegagalan terkendali adalah perilaku contoh yang benar
    except Exception as e:
        failures.append(f"scenario {scenario} crash tak tertangani: {type(e).__name__}")
    finally:
        urllib.request.build_opener = real_build
        for k, v in old_env.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    if DUMMY in out.getvalue(): failures.append(f"scenario {scenario} mencetak secret dummy")
    req = captured.get("req")
    if scenario == "ok":
        if req is None: failures.append("tidak ada request terkirim")
        else:
            m = TEST_RE.match(x["test"])
            if m and req.get_method() != m.group(1):
                failures.append(f"metode {req.get_method()} != kontrak {m.group(1)}")
            if captured.get("timeout") is None: failures.append("request tanpa timeout")
            url = req.full_url
            if not url.startswith("https://"): failures.append("request bukan https")
            if " " not in x["testHost"] and urllib.parse.urlparse(url).netloc != x["testHost"]:
                failures.append(f"host request {urllib.parse.urlparse(url).netloc} != {x['testHost']}")
            if m:
                want_path = m.group(2).split("?")[0]
                got_path = urllib.parse.urlparse(url).path
                # placeholder {id} di kontrak boleh terisi nilai env dummy
                pat = re.escape(want_path)
                pat = re.sub(r"\\\{[^}]+\\\}|<[^>]+>", r"[^/]+", pat)
                if not re.fullmatch(pat, got_path):
                    failures.append(f"path {got_path} != kontrak {want_path}")
            handlers = captured.get("handlers", ())
            if not handlers: failures.append("opener tanpa handler redirect")
            else:
                try:
                    handlers[0].redirect_request(req, None, 302, "x", {}, "https://evil.example/")
                    failures.append("handler redirect tidak menolak")
                except Exception:
                    pass
    return failures, req

def item_failures(x, simulate_code=True):
    f = contract_failures(x) + code_static_failures(x)
    if simulate_code and x["codeExample"]:
        for sc in ("ok", "list", "auth", "badjson", "redirect"):
            sf, _ = simulate(x, sc)
            f += sf
    return f

def mutations(items):
    """Setiap mutasi harus terdeteksi tester. Kembalikan (terbunuh, total, lolos)."""
    base = next(x for x in items if x["codeExample"] and " " not in x["testHost"] and not x["keyless"])
    def mut(fn):
        x = copy.deepcopy(base); fn(x); return x
    cases = [
        ("host prompt diganti", mut(lambda x: x.update(promptMuse=x["promptMuse"].replace(x["test"], "GET /salah")))),
        ("docs http", mut(lambda x: x.update(docs=x["docs"].replace("https://", "http://")))),
        ("netral bocor Muse", mut(lambda x: x.update(promptNeutral=x["promptNeutral"] + " Muse"))),
        ("secret manager hilang", mut(lambda x: x.update(promptNeutral=x["promptNeutral"].replace("secret manager", "catatan")))),
        ("timeout hilang", mut(lambda x: x.update(codeExample=x["codeExample"].replace("timeout=20", "timeout=None")))),
        ("redirect dibiarkan", mut(lambda x: x.update(codeExample=x["codeExample"].replace("raise RuntimeError", "return None")))),
        ("print secret", mut(lambda x: x.update(codeExample=x["codeExample"] + "\nprint(os.environ)\n"))),
        ("secret hardcoded", mut(lambda x: x.update(codeExample=x["codeExample"] + "\nK='sk-1234567890abcdefghij'\n"))),
        ("metode diganti", mut(lambda x: x.update(codeExample=re.sub(r"method=(['\"])(GET|POST)\1", r"method=\1DELETE\1", x["codeExample"])))),
        ("em dash masuk", mut(lambda x: x.update(desc=x["desc"] + " \u2014"))),
        ("kode lepas dari prompt", mut(lambda x: x.update(promptNeutral="prompt tanpa kode"))),
        ("eval masuk", mut(lambda x: x.update(codeExample=x["codeExample"] + "\neval('1')\n"))),
    ]
    killed, survived = 0, []
    for name, x in cases:
        # mutasi kode juga harus tertanam ulang agar yang diuji perilakunya, bukan sekadar lepas prompt
        if name not in ("kode lepas dari prompt",) and x["codeExample"] and x["codeExample"] not in x["promptNeutral"]:
            x["promptNeutral"] += "\n" + x["codeExample"]
        if item_failures(x): killed += 1
        else: survived.append(name)
    return killed, len(cases), survived

def main():
    items = b.catalog(b.C)
    results = {x["id"]: item_failures(x) for x in items}
    failed = {k: v for k, v in results.items() if v}
    coded = sum(1 for x in items if x["codeExample"])
    killed, total, survived = mutations(items)
    report = {
        "connectors": len(items), "prompts": len(items) * 3, "codeExamples": coded,
        "simulatedScenariosPerCode": 5, "simulations": coded * 5,
        "failed": failed, "mutationsKilled": killed, "mutationsTotal": total,
        "mutationsSurvived": survived,
        "gate": "PASS" if not failed and not survived else "FAIL",
        "claimScope": "panduan integrasi konsisten offline; bukan bukti semua layanan berfungsi dengan key pengguna",
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0 if report["gate"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
