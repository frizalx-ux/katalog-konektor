"""Siapkan berkas deploy Katalog Konektor dari index.html hasil build.py.

Kenapa ada: index.html utuh terlalu besar untuk satu argumen inline Vercel,
jadi data dipecah jadi data-1.js dan seterusnya (10 konektor per berkas),
shell index.html kecil, plus vercel.json berisi header keamanan dengan
hash CSP untuk script dan style inline di shell.

Jalankan sesudah build.py: python3 prepare_deploy.py
Hasil di folder deploy/: index.html, data-*.js, vercel.json.
vercel.json yang sama juga ditulis di root katalog sebagai sumber tercatat.
Hash CSP berubah setiap isi shell berubah, jadi jangan deploy shell baru
dengan vercel.json lama. Selalu jalankan skrip ini sebelum deploy.
"""
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHUNK = 10


def sha256_b64(text):
    return base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode()


def split_page(html):
    m = re.search(r"<script>(.*?)</script>", html, re.S)
    if not m:
        raise ValueError("Script utama tidak ditemukan")
    script = m.group(1)
    prefix = "\nconst DATA="
    if not script.startswith(prefix):
        raise ValueError("Format script berubah, periksa template.html")
    decoder = json.JSONDecoder()
    data, end = decoder.raw_decode(script[len(prefix):])
    rest = script[len(prefix) + end:]
    if not rest.startswith(", CATS="):
        raise ValueError("Penanda CATS tidak ditemukan sesudah DATA")
    cats, end2 = decoder.raw_decode(rest[len(", CATS="):])
    tail = rest[len(", CATS=") + end2:]
    if not tail.startswith(";"):
        raise ValueError("Format sesudah CATS berubah")

    def script_json(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")

    chunks = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)]
    chunk_tags = "".join(
        f'<script src="data-{i + 1}.js"></script>' for i in range(len(chunks))
    )
    main = "\nconst CATS=" + script_json(cats) + tail
    shell_script = (
        "<script>const DATA=[];</script>" + chunk_tags + "<script>" + main + "</script>"
    )
    shell = html[:m.start()] + shell_script + html[m.end():]
    chunk_files = {
        f"data-{i + 1}.js": "DATA.push(..." + script_json(chunk) + ");\n"
        for i, chunk in enumerate(chunks)
    }
    return shell, chunk_files


def vercel_config(shell):
    script_hashes = [
        sha256_b64(m.group(1))
        for m in re.finditer(r"<script>(.*?)</script>", shell, re.S)
        if m.group(1)
    ]
    style_hashes = [
        sha256_b64(m.group(1))
        for m in re.finditer(r"<style>(.*?)</style>", shell, re.S)
    ]
    script_src = " ".join(["'self'"] + [f"'sha256-{h}'" for h in script_hashes])
    style_src = " ".join(
        ["'self'", "https://fonts.googleapis.com"]
        + [f"'sha256-{h}'" for h in style_hashes]
    )
    csp = "; ".join([
        "default-src 'none'",
        f"script-src {script_src}",
        f"style-src {style_src}",
        "font-src https://fonts.gstatic.com",
        "img-src 'self'",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "frame-ancestors 'none'",
        "manifest-src 'self'",
        "worker-src 'none'",
        "media-src 'none'",
        "upgrade-insecure-requests",
    ])
    headers = [
        {"key": "Content-Security-Policy", "value": csp},
        {"key": "X-Frame-Options", "value": "DENY"},
        {"key": "X-Content-Type-Options", "value": "nosniff"},
        {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
        {"key": "Permissions-Policy", "value": (
            "camera=(), microphone=(), geolocation=(), payment=(), usb=(), "
            "serial=(), hid=(), midi=(), magnetometer=(), "
            "gyroscope=(), accelerometer=(), fullscreen=(), clipboard-write=(self)"
        )},
        {"key": "Cross-Origin-Opener-Policy", "value": "same-origin"},
        {"key": "Cross-Origin-Resource-Policy", "value": "same-origin"},
    ]
    return {"headers": [{"source": "/(.*)", "headers": headers}]}


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    shell, chunk_files = split_page(html)
    config = vercel_config(shell)
    deploy = ROOT / "deploy"
    deploy.mkdir(exist_ok=True)
    for old in deploy.glob("data-*.js"):
        old.unlink()
    (deploy / "index.html").write_text(shell, encoding="utf-8")
    for name, content in chunk_files.items():
        (deploy / name).write_text(content, encoding="utf-8")
    config_text = json.dumps(config, indent=2) + "\n"
    (deploy / "vercel.json").write_text(config_text, encoding="utf-8")
    (ROOT / "vercel.json").write_text(config_text, encoding="utf-8")
    print(f"shell {len(shell.encode('utf-8'))} byte, {len(chunk_files)} berkas data, vercel.json ditulis")


if __name__ == "__main__":
    main()
