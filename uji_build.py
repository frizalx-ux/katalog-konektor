"""Tes regresi lokal dengan pustaka standar Python. Tidak menghubungi API."""
import base64
from contextlib import redirect_stderr, redirect_stdout
import gzip
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import build as b


class TestCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = b.catalog(b.C)
        cls.lookup = {item["id"]: item for item in cls.items}
        cls.tpl = (b.ROOT / "template.html").read_text(encoding="utf-8")

    def test_counts_and_ids(self):
        # Nilai acuan snapshot 26 Des 2026, tidak dipakai UI.
        self.assertEqual(len(self.items), 55)
        self.assertEqual(len(self.lookup), len(self.items))
        self.assertEqual(len({x["cat"] for x in self.items}), 11)
        self.assertIn("tiktok-shop--tokopedia-seller", self.lookup)

    def test_public(self):
        keys = {x["id"] for x in self.items if x["keyless"]}
        self.assertEqual(keys, {"bmkg-data-terbuka", "hacker-news", "openstreetmap-nominatim"})
        for x in self.items:
            p = x["prompt"].lower()
            self.assertIn("settings > connectors", p)
            if x["keyless"]:
                self.assertIn("lewati halaman isian aman", p)
            else:
                self.assertIn("hanya halaman isian aman muse", p)
                self.assertIn("jangan simpan key di file", p)
            if not x["reviewOnly"]:
                self.assertIn(x["testHost"], x["prompt"])
                self.assertIn(x["test"], x["prompt"])
                self.assertIn("tes pertama baca saja", p)
        self.assertIn("jangan buat helper", self.lookup["openstreetmap-nominatim"]["prompt"].lower())
        self.assertIn("60 permintaan/menit", self.lookup["bmkg-data-terbuka"]["prompt"])

    def test_neutral_mode(self):
        coded=[x for x in self.items if x["codeExample"]]
        self.assertEqual(len(coded),49)
        for x in self.items:
            n=x["promptNeutral"]
            self.assertNotIn("Muse",n)
            self.assertNotIn("Settings > Connectors",n)
            self.assertIn("integrasi resmi",n)
            if x["keyless"] or x["reviewOnly"]:
                self.assertNotIn("secret manager",n)
            else:
                self.assertIn("environment variable atau secret manager",n)
                self.assertIn("jangan pernah meminta key",n)
            if x["codeExample"]:
                compile(x["codeExample"],x["id"],"exec")
                self.assertIn(x["codeExample"],n)
                self.assertIn("NoRedirect",x["codeExample"])
            if x["signed"] or x["reviewOnly"]:
                self.assertIsNone(x["codeExample"])
        self.assertIn('"Authorization": "Key "',self.lookup["falai"]["codeExample"])
        self.assertIn('"Notion-Version": "2022-06-28"',self.lookup["notion"]["codeExample"])
        for x in coded:
            self.assertIn("HTTPError",x["codeExample"])
            self.assertNotIn("fx-studio-connector-catalog",x["codeExample"])
            if "_BASE_URL" in x["codeExample"]:
                self.assertIn("_EXPECTED_HOST",x["codeExample"])
        for slug in ("telegram-bot",):
            self.assertIn("kredensial memang berada di URL",self.lookup[slug]["prompt"])
            self.assertIn("kredensial memang berada di URL",self.lookup[slug]["promptNeutral"])
        self.assertIn("/bot<token>/getMe",self.lookup["telegram-bot"]["test"])
        self.assertIn("Platform lain",self.tpl)
        self.assertIn("promptNeutral",self.tpl)
        self.assertNotIn("$('q').focus",self.tpl)


    def test_instinct_mode(self):
        self.assertEqual(set(b.INSTINCT_NOTES), set(self.lookup))
        for x in self.items:
            p = x["promptInstinct"]
            self.assertIn("Instinct", p)
            self.assertIn("Catatan Instinct:", p)
            self.assertNotIn("Settings > Connectors", p)
            self.assertNotIn("\u2014", p)
            self.assertNotIn("\u2013", p)
            self.assertNotIn("environment variable", p.lower())
            self.assertNotIn("secret manager", p.lower())
            self.assertNotIn("runtime", p.lower())
            if x["reviewOnly"]:
                self.assertIn("Jangan aktifkan", p)
                self.assertNotIn("gunakan itu saja", p)
            else:
                self.assertIn(x["docs"], p)
                self.assertIn(x["test"], p)
                self.assertIn("tes pertama baca saja", p.lower())
            if x["id"] in b.INSTINCT_OFFICIAL:
                self.assertIn("Connectors Instinct", p)
                self.assertIn("jangan minta token", p.lower())
            elif x["keyless"] and not x["reviewOnly"]:
                self.assertIn("tanpa key", p.lower())
                self.assertIn("alat HTTP", p)
            elif not x["reviewOnly"]:
                self.assertIn("Jangan pernah meminta key", p)
                self.assertIn("Vault", p)
                self.assertIn("endpoint publik HTTPS", p)
                self.assertIn("workflow n8n atau Activepieces milik saya", p)
                self.assertIn("berhenti dan minta cara aman", p)
        self.assertIn("data-mode=\"Instinct\"", self.tpl)
        self.assertIn("promptInstinct", self.tpl)
        self.assertIn("INSTINCT_OFFICIAL", self.tpl)
        self.assertIn("mode==='Instinct'&&tab==='code'", self.tpl)

    def run_example(self, slug, payload=b'{}', config=None, exc=None):
        """Jalankan contoh dari snapshot lokal. Cegah semua koneksi jaringan."""
        code = self.lookup[slug]["codeExample"]
        env = {b.env_name(slug): "DUMMY_ONLY"}
        if slug in b.INSTANCE:
            host = "demo.upstash.io" if slug == "upstash-redis" else "demo.invalid"
            prefix = slug.upper().replace("-", "_")
            env[prefix + "_BASE_URL"] = "https://" + host + "/"
            env[prefix + "_EXPECTED_HOST"] = host
        env.update({"TELEGRAM_BOT_API_KEY": "123:DUMMY_ONLY", "WABLAS_API_KEY": "DUMMY_ONLY.SECRET",
                    "STRIPE_API_KEY": "rk_test_DUMMY_ONLY", "BITESHIP_API_KEY": "biteship_test.DUMMY_ONLY",
                    "KAGGLE_USERNAME": "dummy", "POSTHOG_REGION": "us",
                    "WHATSAPP_CLOUD_API_PHONE_NUMBER_ID": "12345", "MIDTRANS_ORDER_ID": "order-1"})
        env.update(config or {})
        output, scope = io.StringIO(), {}
        response = io.BytesIO(payload)
        response.status = 200
        with patch.dict(os.environ, env, clear=True), redirect_stdout(output), redirect_stderr(output), \
             patch("socket.create_connection", side_effect=AssertionError("Jaringan dilarang")), \
             patch("urllib.request.OpenerDirector.open", return_value=response, side_effect=exc) as send:
            try:
                exec(compile(code, slug, "exec"), scope)
            except SystemExit as stopped:
                print(stopped.code)
                failed = True
            else:
                failed = False
        self.assertLessEqual(send.call_count, 1)
        if send.called:
            self.assertEqual(send.call_args.kwargs["timeout"], 20)
        text = output.getvalue()
        self.assertNotIn("DUMMY_ONLY", text)
        return send.call_args.args[0] if send.called else None, text, failed, scope

    def test_generated_requests(self):
        bearer = set(("slack stripe biteship resend turso supabase neon upstash-redis notion airtable "
                      "todoist github cloudflare vercel botkeep altare freestyle prized posthog sentry "
                      "meta-graph whatsapp-cloud-api openai-api groq openrouter amd-token-lab fortytwo "
                      "freellmapi-self-hosted replicate").split())
        direct = {"waha-whatsapp": "x-api-key", "fonnte": "authorization", "linear": "authorization",
                  "pinecone": "api-key", "rajaongkir": "key", "n8n": "x-n8n-api-key",
                  "e2b": "x-api-key", "instabox": "x-api-key", "claude-api": "x-api-key",
                  "elevenlabs": "xi-api-key", "gemini-api": "x-goog-api-key",
                  "youtube-data-api": "x-goog-api-key"}
        versions = {"notion": ("notion-version", "2022-06-28"), "pinecone": ("x-pinecone-api-version", "2026-10"),
                    "claude-api": ("anthropic-version", "2023-06-01")}
        special = {"falai": "Key DUMMY_ONLY", "wablas": "DUMMY_ONLY.SECRET",
                   "xendit": "Basic " + base64.b64encode(b"DUMMY_ONLY:").decode(),
                   "midtrans": "Basic " + base64.b64encode(b"DUMMY_ONLY:").decode(),
                   "kaggle": "Basic " + base64.b64encode(b"dummy:DUMMY_ONLY").decode()}
        ids = bearer | direct.keys() | special.keys() | {"telegram-bot", "hacker-news", "bmkg-data-terbuka"}
        self.assertEqual({x["id"] for x in self.items if x["codeExample"]}, ids)
        self.assertEqual(len(ids), 49)
        for slug in sorted(ids):
            with self.subTest(slug=slug):
                req, _, failed, scope = self.run_example(slug, b'{"status":true,"device_status":"connect","ok":true,'
                    b'"success":true,"result":{"status":"active"},"data":{"viewer":{"id":"1"}}}'
                    if slug != "upstash-redis" else b'{"result":"PONG"}')
                self.assertFalse(failed)
                self.assertIsNotNone(req)
                self.assertEqual(req.type, "https")
                if slug not in {"telegram-bot", "whatsapp-cloud-api", "midtrans"}:
                    self.assertEqual(req.selector, self.lookup[slug]["test"].split()[1])
                if slug not in b.INSTANCE:
                    self.assertEqual(req.host, self.lookup[slug]["testHost"])
                post = slug in {"slack", "linear", "fonnte"}
                self.assertEqual(req.get_method(), "POST" if post else "GET")
                if post:
                    self.assertEqual(json.loads(req.data),
                                     {"query": "query { viewer { id } }"} if slug == "linear" else {})
                else:
                    self.assertIsNone(req.data)
                expected = {}
                if slug in bearer:
                    key = {"stripe": "rk_test_DUMMY_ONLY", "biteship": "biteship_test.DUMMY_ONLY"}.get(slug, "DUMMY_ONLY")
                    expected["authorization"] = "Bearer " + key
                elif slug in direct:
                    expected[direct[slug]] = "DUMMY_ONLY"
                elif slug in special:
                    expected["authorization"] = special[slug]
                if slug in versions:
                    expected[versions[slug][0]] = versions[slug][1]
                self.assertEqual({k.lower(): v for k, v in req.header_items()
                                  if k.lower() not in {"user-agent", "content-type"}}, expected)
                if slug == "telegram-bot":
                    self.assertEqual(req.selector, "/bot123:DUMMY_ONLY/getMe")
                else:
                    self.assertNotIn("DUMMY_ONLY", req.full_url)
                if slug == "youtube-data-api":
                    self.assertNotIn("key=", req.selector)
                with self.assertRaises(RuntimeError):
                    scope["NoRedirect"]().redirect_request(req, None, 302, "", {}, "https://else.invalid/")

    def test_reject_unconfirmed_instance(self):
        for slug in b.INSTANCE:
            name = slug.upper().replace("-", "_") + "_BASE_URL"
            host = "demo.upstash.io" if slug == "upstash-redis" else "demo.invalid"
            for bad in ("http://" + host, "https://other.invalid", "https://user@" + host,
                        "https://" + host + "?key=DUMMY_ONLY", "https://" + host + "#a",
                        "https://" + host + ":bad", "https://" + host + "/../", "https://" + host + "/%2f"):
                with self.subTest(slug=slug, url=bad):
                    req, _, failed, _ = self.run_example(slug, config={name: bad})
                    self.assertTrue(failed)
                    self.assertIsNone(req)
        req, _, failed, _ = self.run_example("posthog", config={"POSTHOG_REGION": "eu"})
        self.assertTrue(failed); self.assertIsNone(req)
        for slug, bad in (("stripe", "rk_live_DUMMY_ONLY"), ("biteship", "biteship_live.DUMMY_ONLY"),
                          ("telegram-bot", "123:DUMMY_ONLY bad"), ("wablas", "DUMMY_ONLY"),
                          ("notion", ""), ("notion", "DUMMY_ONLY\n")):
            req, _, failed, _ = self.run_example(slug, config={b.env_name(slug): bad})
            self.assertTrue(failed); self.assertIsNone(req)

    def test_safe_output(self):
        for slug, data in (("slack", b'{"ok":false}'), ("linear", b'{"errors":[{}]}'),
                           ("telegram-bot", b'{"ok":false}'), ("fonnte", b'{"status":false}'),
                           ("cloudflare", b'{"success":true,"result":{"status":"disabled"}}'),
                           ("github", b'<html>'), ("github", b' ' * 2097153)):
            self.assertTrue(self.run_example(slug, data)[2])
        for exc in (TimeoutError("DUMMY_ONLY"), RuntimeError("DUMMY_ONLY"),
                    urllib.error.URLError("DUMMY_ONLY"),
                    urllib.error.HTTPError("https://example.invalid/", 403, "DUMMY_ONLY", {}, None)):
            self.assertTrue(self.run_example("github", exc=exc)[2])
        self.run_example("github", b'{"DUMMY_ONLY":"value"}')
        _, text, failed, _ = self.run_example("fonnte", b'{"status":true,"device_status":"connect","device":"DUMMY_ONLY"}')
        self.assertFalse(failed)
        self.assertEqual(text.strip(), "status True device_status connect")

    def test_interface_guards(self):
        for x in self.items:
            self.assertNotRegex(x["promptNeutral"], r"(?i)\bmuse\b|settings\s*>\s*connectors|halaman isian aman")
            if x["keyless"]:
                self.assertNotIn("Simpan rahasia di environment variable", x["promptNeutral"])
            if x["reviewOnly"]:
                for field in ("promptNeutral", "promptMuse"):
                    self.assertIn("Jangan aktifkan", x[field])
                    self.assertNotIn("gunakan itu saja", x[field])
        self.assertNotIn("menulis helpernya", self.tpl)
        self.assertNotIn("createElement('textarea')", self.tpl)
        self.assertNotIn("autofocus", self.tpl.lower())
        self.assertNotIn("$('q').focus", self.tpl.split("$('barToggle').onclick")[1].split(";")[0])
        self.assertNotIn("openDrawer(x,from,true)", self.tpl)
        self.assertIn("aria-controls',pre.id", self.tpl)
        self.assertIn("drawerStatus", self.tpl)
        self.assertIn("Fredoka", self.tpl)
        self.assertIn("CAT_COLORS", self.tpl)
        compact = b.browser_data(self.items)
        for original, view in zip(self.items, compact):
            self.assertNotIn("prompt", view)
            self.assertEqual(dict(view, prompt=view["promptMuse"]), original)


    def test_signed(self):
        signed = [x for x in self.items if x["signed"]]
        self.assertEqual({x["id"] for x in signed},
                         {"shopee-open-platform", "tiktok-shop--tokopedia-seller",
                          "lazada-open-platform", "doku"})
        for x in signed:
            p = x["prompt"]
            self.assertLess(p.index("Jika tidak didukung, berhenti"), p.index("\n3."))
            self.assertIn("Jangan akali", p)

    def test_test_hosts(self):
        for name, host in (("doku", "api-sandbox.doku.com"), ("midtrans", "api.sandbox.midtrans.com"),
                           ("falai", "api.fal.ai")):
            x = self.lookup[name]
            self.assertEqual(x["testHost"], host)
            if name != "falai":  # falai prompt sengaja menjelaskan dua host
                self.assertNotIn(x["host"], x["prompt"])
        self.assertIn("&forHandle=", self.lookup["youtube-data-api"]["test"])
        self.assertIn("POST /device", self.lookup["fonnte"]["test"])

    def test_bad_rows(self):
        for rows in ([], [b.C[0][:-1]], [b.C[0], b.C[0]]):
            with self.assertRaises(ValueError):
                b.catalog(rows)
        for index, bad in ((0, "+"), (1, "Semua"), (2, ""), (3, "abc"), (4, "Tanpa key"),
                           (5, "a\u2014b"), (8, "http://example.org/"), (8, "https://x@a.org/"),
                           (8, "data:text/plain,test"), (9, "True"), (10, 1)):
            row = list(b.C[0])
            row[index] = bad
            with self.subTest(index=index, bad=bad), self.assertRaises(ValueError):
                b.catalog([row])

    def test_script_context(self):
        sample = dict(self.items[0], cat="</ScRiPt> & test", desc="</script> __CATS__ <token> 雨")
        markup = b.page([sample], self.tpl)
        self.assertEqual(markup.lower().count("</script>"), 1)
        data, rest = markup.split("const DATA=", 1)[1].split(", CATS=", 1)
        self.assertEqual(json.loads(data), [sample])
        self.assertEqual(json.JSONDecoder().raw_decode(rest)[0], [sample["cat"]])
        self.assertNotIn("innerHTML", markup)
        for bad in ("__CATS__", self.tpl + "__DATA__"):
            with self.assertRaises(ValueError):
                b.page([sample], bad)

    def test_build_from_other_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            project = root / "katalog"
            project.mkdir()
            for file in ("build.py", "template.html", "instinct-notes.json"):
                (project / file).write_bytes((b.ROOT / file).read_bytes())
            subprocess.run([sys.executable, str(project / "build.py")], cwd=root,
                           check=True, capture_output=True)
            html = (project / "index.html").read_text(encoding="utf-8")
            self.assertEqual(html, b.page(b.browser_data(self.items), self.tpl))
            self.assertEqual(self.items, json.loads((project / "connectors.json").read_text(encoding="utf-8")))
            self.assertFalse((root / "index.html").exists())
            self.assertNotIn("\u2014", html)
            print("Ukuran HTML (byte)", len(html.encode()), "gzip -9", len(gzip.compress(html.encode(), mtime=0)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
