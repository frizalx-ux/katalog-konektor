"""Katalog statis. Jalankan dengan Python 3 dari direktori mana pun."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent

# name, cat, desc, host, auth, cost, needs, test, docs, official(bool), signed(bool)
C=[
("Shopee Open Platform","Marketplace","Kelola toko Shopee: produk, pesanan, stok, dari chat.","partner.shopeemobile.com","OAuth toko + tanda tangan HMAC-SHA256","Perlu persetujuan aplikasi partner","Aplikasi Shopee disetujui, partner ID dan key, izin toko, shop ID","GET /api/v2/shop/get_shop_info","https://open.shopee.com/developer-guide/16",False,True),
("TikTok Shop + Tokopedia Seller","Marketplace","Kelola toko TikTok Shop dan Tokopedia seller dalam satu API.","open-api.tiktokglobalshop.com","OAuth seller, header x-tts-access-token + tanda tangan HMAC","Perlu persetujuan aplikasi partner","Aplikasi Partner Center, app key dan secret, izin seller, shop cipher","GET /authorization/202309/shops","https://partner.tiktokshop.com/docv2/page/650b1f2ff1fd3102b93c6d3d",False,True),
("Lazada Open Platform","Marketplace","Produk, pesanan, dan stok toko Lazada dari chat.","api.lazada.co.id","app_key + access_token + tanda tangan HMAC-SHA256","Perlu persetujuan aplikasi","Aplikasi Lazada, app key dan secret, token OAuth seller","GET /rest/seller/get","https://open.lazada.com/apps/doc/api?path=%2Fseller%2Fget",False,True),
("WAHA WhatsApp","WhatsApp & Pesan","WhatsApp dari server kamu sendiri, kirim dan terima pesan lewat API.","server WAHA kamu sendiri","Header X-Api-Key","Gratis, bayar server sendiri","Server WAHA jalan di HTTPS, API key, sesi WhatsApp terhubung","GET /api/sessions","https://waha.devlike.pro/docs/overview/quick-start/",False,False),
("Fonnte","WhatsApp & Pesan","Kirim WhatsApp lewat gateway Fonnte, populer di Indonesia.","api.fonnte.com","Header Authorization berisi token device","Paket berbayar sesuai kuota","Akun Fonnte, device WhatsApp terhubung, token device","POST /device (tampilkan hanya status dan device_status)","https://docs.fonnte.com/api-device-profile/",False,False),
("Wablas","WhatsApp & Pesan","Gateway WhatsApp Indonesia dengan laporan pengiriman.","deu.wablas.com","Header Authorization token.secret","Trial, lalu berbayar per device","Akun Wablas server deu (contoh ini deu.wablas.com, server lain wajib ganti host), device terhubung, token dan secret key format token.secret","GET /api/report-realtime","https://deu.wablas.com/documentation/api",False,False),
("WhatsApp Cloud API","WhatsApp & Pesan","WhatsApp resmi dari Meta, nomor bisnis dan template pesan.","graph.facebook.com","Bearer access token","Nomor tes gratis, produksi per pesan terkirim","Aplikasi Meta, WABA, phone number ID, token sistem, webhook HTTPS","GET /v21.0/{phone_number_id}","https://developers.facebook.com",False,False),
("Telegram Bot","WhatsApp & Pesan","Bot Telegram buat notifikasi dan perintah dari chat.","api.telegram.org","Token bot di URL","Gratis","Akun Telegram, bot dari BotFather","GET /bot<token>/getMe","https://core.telegram.org/bots/tutorial",False,False),
("Slack","WhatsApp & Pesan","Baca dan kirim pesan channel Slack workspace kamu.","slack.com","Bearer bot atau user token","Workspace gratis ada, berbayar di atasnya","Workspace, aplikasi Slack terpasang, token sesuai cakupan","POST /api/auth.test","https://docs.slack.dev/reference/methods/auth.test/",True,False),
("Midtrans","Pembayaran","Pembayaran Indonesia: QRIS, VA, e-wallet, kartu.","api.midtrans.com","Basic auth, server key","Sandbox gratis, produksi per transaksi","Akun merchant, server key sandbox dan order_id transaksi sandbox yang sudah ada","GET /v2/{order_id}/status di sandbox","https://docs.midtrans.com/docs/get-status-api-requests",False,False),
("Xendit","Pembayaran","Invoice, VA, e-wallet, dan disbursement Indonesia.","api.xendit.co","Basic auth, secret key sebagai username","Mode tes gratis, produksi per transaksi","Akun Xendit, secret key dengan izin seperlunya","GET /balance?account_type=CASH","https://docs.xendit.co/apidocs/get-balance",False,False),
("DOKU","Pembayaran","Checkout pembayaran Indonesia dari DOKU.","api.doku.com","Header Client-Id + tanda tangan HMAC-SHA256","Sandbox ada, produksi per transaksi","Akun merchant, client ID, secret key dan invoice sandbox yang sudah ada","GET /orders/v1/status/{invoice} di sandbox, minimal 60 detik sesudah pembayaran selesai","https://developers.doku.com/get-started-with-doku-api/check-status-api/non-snap",False,True),
("Stripe","Pembayaran","Pembayaran global, langganan, dan invoice.","api.stripe.com","Bearer restricted key","Sandbox gratis, produksi per transaksi","Akun Stripe, restricted key tes dulu","GET /v1/balance dengan key tes","https://docs.stripe.com/api/balance/balance_retrieve",True,False),
("RajaOngkir","Pengiriman","Cek ongkir dan tujuan pengiriman seluruh Indonesia.","rajaongkir.komerce.id","Header key berisi API key","Gratis ada batas harian, berbayar di atasnya","Akun RajaOngkir Komerce dan API key","GET /api/v1/destination/province","https://www.rajaongkir.com/docs/shipping-cost/getting_started/about",False,False),
("Biteship","Pengiriman","Kirim paket multi kurir, cek tarif, lacak resi.","api.biteship.com","Bearer API key","Sandbox gratis, kirim asli berbayar saldo","Akun Biteship, key sandbox dulu, saldo buat kirim asli","GET /v1/couriers","https://biteship.com/en/docs/api/authentication",False,False),
("Resend","Email","Kirim email transaksional dari domain kamu sendiri.","api.resend.com","Bearer API key","Gratis ada, berbayar di atas batas","Akun Resend, API key, domain terverifikasi","GET /emails","https://resend.com/docs",False,False),
("Turso","Database","Database SQLite di cloud, kelola organisasi dan database.","api.turso.tech","Bearer platform API token","Gratis ada","Akun Turso, platform API token","GET /v1/organizations","https://docs.turso.tech/api-reference/organizations/list",False,False),
("Supabase","Database","Kelola proyek Supabase: database, auth, storage.","api.supabase.com","Bearer personal access token","Gratis ada","Akun Supabase, personal access token","GET /v1/projects","https://supabase.com/docs/guides/platform/personal-access-tokens",False,False),
("Neon","Database","Postgres serverless, cabang database per fitur.","console.neon.tech","Bearer API key","Gratis ada","Akun Neon, API key sesuai cakupan","GET /api/v2/projects","https://neon.com/docs/reference/api/projects/list-projects",False,False),
("Pinecone","Database","Vector database buat pencarian makna dan RAG.","api.pinecone.io","Header Api-Key","Gratis ada","Akun Pinecone, proyek, API key, index","GET /indexes","https://docs.pinecone.io/reference/api/2024-10/control-plane/list_indexes",False,False),
("Upstash Redis","Database","Redis serverless lewat REST, cache dan antrean.","host REST database kamu di upstash.io","Bearer REST token, ada token baca saja","Gratis ada, berbayar per perintah","Akun Upstash, database Redis, REST URL dan token","GET /ping di REST URL database","https://upstash.com/docs/redis/features/restapi",False,False),
("n8n","Produktivitas","Otomasi workflow n8n, jalankan dan pantau dari chat.","server n8n kamu atau app.n8n.cloud","Header X-N8N-API-KEY","Self-host termasuk, Cloud API paket berbayar","n8n jalan, API aktif, API key dari Settings","GET /api/v1/workflows?limit=1","https://docs.n8n.io/connect/n8n-api/authentication",False,False),
("Notion","Produktivitas","Halaman dan database Notion dari chat.","api.notion.com","Bearer token + header Notion-Version","API termasuk di paket gratis dan berbayar","Workspace, token koneksi, halaman dibagikan ke koneksi","GET /v1/users/me","https://developers.notion.com/reference/authentication",True,False),
("Airtable","Produktivitas","Tabel Airtable jadi database ringan buat agent.","api.airtable.com","Bearer personal access token","Gratis terbatas, berbayar di atasnya","Akun Airtable, token dengan cakupan dan base pilihan","GET /v0/meta/whoami","https://airtable.com/developers/web",False,False),
("Linear","Produktivitas","Issue dan proyek Linear dari chat.","api.linear.app","API key mentah di header Authorization","Workspace gratis ada","Workspace Linear, personal API key","POST /graphql query viewer","https://linear.app/developers",True,False),
("Todoist","Produktivitas","Daftar tugas Todoist, tambah dan selesaikan dari chat.","api.todoist.com","Bearer API token","Paket gratis ada, API termasuk","Akun Todoist, token dari Settings Integrations","GET /api/v1/projects?limit=1","https://developer.todoist.com/rest/v2/",True,False),
("GitHub","Developer","Repo, issue, dan pull request GitHub.","api.github.com","Bearer token izin seperlunya","Gratis dengan batas laju","Akun GitHub, token izin paling sempit","GET /user","https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api",True,False),
("Cloudflare","Hosting & Deploy","DNS, tunnel, dan Workers Cloudflare.","api.cloudflare.com","Bearer API token sesuai cakupan","Paket gratis ada, sebagian per pemakaian","Akun Cloudflare, API token sesuai cakupan","GET /client/v4/user/tokens/verify","https://developers.cloudflare.com/fundamentals/api/get-started/create-token",True,False),
("Vercel","Hosting & Deploy","Deploy dan pantau proyek Vercel.","api.vercel.com","Bearer access token","Hobby gratis ada","Akun Vercel, token, team ID kalau tim","GET /v2/user","https://vercel.com/docs/rest-api/",True,False),
("Botkeep","Hosting & Deploy","Hosting aplikasi dan bot di Botkeep.","api.botkeep.cloud","Bearer API key","Paket gratis ada","Akun Botkeep, API key dari panel Developer","GET /api/v1/developer/workloads","https://botkeep.cloud",False,False),
("Altare","Hosting & Deploy","Deploy aplikasi di Altare dari chat.","console.altare.gg","Bearer team API token","Sesuai paket Altare","Akun Altare, team API token","GET /api/openapi.json","https://console.altare.gg/api/openapi.json",False,False),
("InstaBox","Hosting & Deploy","Mesin build dan sandbox InstaBox.","api.instabox.sh","Header X-API-Key","Sesuai paket InstaBox","Akun InstaBox, API key","GET /v1/machines","https://instabox.sh",False,False),
("Freestyle","Hosting & Deploy","VM dan sandbox Freestyle buat agent.","api.freestyle.sh","Bearer API token","Sesuai pemakaian","Akun Freestyle, API token","GET /v5/vms","https://api.freestyle.sh/openapi.json",False,False),
("Prized","Hosting & Deploy","Box Ubuntu dan microVM per detik.","api.prized.dev","Bearer API key","Per detik pemakaian","Akun Prized, API key dari Dashboard Settings","GET /api/v1/me","https://prized.dev",False,False),
("Simular Box","Hosting & Deploy","Komputer cloud Simular lewat MCP.","mcp.box.simular.ai","Bearer personal key","Sesuai paket Simular","Akun Simular Box, personal key","list-tools MCP","https://box.simular.ai/access",False,False),
("E2B","Developer","Sandbox aman buat jalanin kode agent.","api.e2b.app","Header X-API-Key","Paket plus per detik sandbox","Akun E2B, team API key, kredit","GET /v2/sandboxes","https://docs.e2b.dev/api-reference/sandboxes/get-sandbox",False,False),
("Kaggle","Developer","Dataset, notebook, dan GPU Kaggle.","www.kaggle.com","Username dan key Kaggle","Gratis dengan kuota GPU","Akun Kaggle, API token dari Settings","GET /api/v1/datasets/list","https://www.kaggle.com/docs/api",False,False),
("PostHog","Developer","Analitik produk dan feature flag.","us.posthog.com","Bearer personal API key","Gratis ada","Akun PostHog region US (contoh ini us.posthog.com, region EU wajib ganti host), project ID","GET /api/users/@me/","https://posthog.com/docs/api",False,False),
("Sentry","Developer","Error tracking aplikasi dari chat.","sentry.io","Bearer auth token","Gratis ada, berbayar di atas batas event","Akun Sentry, token sesuai cakupan, org slug","GET /api/0/organizations/","https://docs.sentry.io/api/organizations/retrieve-an-organization/",False,False),
("Meta Graph","WhatsApp & Pesan","Facebook dan Instagram Graph API buat halaman dan akun bisnis.","graph.facebook.com","Bearer access token","Gratis dengan batas laju, perlu review aplikasi","Aplikasi Meta, token dengan izin seperlunya","GET /me?fields=id,name","https://developers.facebook.com/docs/graph-api",False,False),
("YouTube Data API","Data Publik","Data publik YouTube: channel, video, pencarian.","youtube.googleapis.com","Header x-goog-api-key","Kuota gratis harian","Proyek Google Cloud, API aktif, API key dibatasi","GET /youtube/v3/channels?part=snippet&forHandle=GoogleDevelopers","https://developers.google.com/youtube/data/reference/rest/v3/channels/list",False,False),
("Hacker News","Data Publik","Cerita dan komentar Hacker News, tanpa key.","hacker-news.firebaseio.com","Tanpa key","Gratis","Tidak perlu akun atau key","GET /v0/topstories.json","https://github.com/HackerNews/API",False,False),
("OpenStreetMap Nominatim","Data Publik","Tinjau kebijakan Nominatim untuk pencarian alamat di aplikasi kamu.","nominatim.openstreetmap.org","Tanpa key, wajib identitas aplikasi","Gratis, hormati batas 1 permintaan per detik","Identitas aplikasi, atribusi, cache hasil","Tinjau kebijakan penggunaan tanpa mengirim permintaan ke API","https://operations.osmfoundation.org/policies/nominatim/",False,False),
("BMKG Data Terbuka","Data Publik","Gempa dan prakiraan cuaca resmi BMKG.","www.bmkg.go.id","Tanpa key","Gratis, cantumkan BMKG sebagai sumber","Tidak perlu key, kode wilayah buat cuaca","GET /publik/gempa","https://data.bmkg.go.id/gempabumi/",False,False),
("OpenAI API","AI Model","Model OpenAI lewat API, terpisah dari langganan ChatGPT.","api.openai.com","Bearer API key","Per pemakaian, perlu billing","Akun platform API, API key, billing","GET /v1/models","https://developers.openai.com/api/reference/resources/models/methods/list",False,False),
("Claude API","AI Model","Model Claude lewat API Anthropic.","api.anthropic.com","Header x-api-key + anthropic-version","Per pemakaian, perlu kredit","Akun Claude Console, API key, kredit","GET /v1/models","https://platform.claude.com/docs/en/api/overview",False,False),
("Gemini API","AI Model","Model Gemini Google, teks gambar dan suara.","generativelanguage.googleapis.com","Header x-goog-api-key","Gratis ada batas, berbayar di atasnya","Akun Google, API key dari AI Studio","GET /v1beta/models","https://ai.google.dev/api",False,False),
("Groq","AI Model","Inferensi model terbuka super cepat.","api.groq.com","Bearer API key","Gratis ada batas per model","Akun GroqCloud dan API key","GET /openai/v1/models","https://console.groq.com/docs/quickstart",False,False),
("OpenRouter","AI Model","Satu key buat banyak model dari banyak penyedia.","openrouter.ai","Bearer API key","Model gratis terbatas, model berbayar pakai kredit","Akun OpenRouter, API key, kredit buat model berbayar","GET /api/v1/key","https://openrouter.ai/docs/quickstart/",False,False),
("AMD Token Lab","AI Model","Model terbuka di GPU AMD Instinct, format OpenAI.","api.tokenlab.amd.com","Bearer API key","Sesuai kredit program AMD","Akun AMD AI Developer Program, API key","GET /v1/models","https://notebooks.amd.com/tokenlab",False,False),
("Fortytwo","AI Model","Inferensi model terbuka dengan swarm cross-check.","api.fortytwo.network","Bearer API key","Prabayar kredit","Akun Fortytwo, API key, saldo kredit","GET /v1/models","https://docs.fortytwo.network/docs/chat-completions",False,False),
("FreeLLMAPI Self-Hosted","AI Model","Gateway model gratis kamu sendiri, format OpenAI.","server FreeLLMAPI kamu sendiri","Bearer API key","Gratis, bayar server sendiri","Server FreeLLMAPI jalan di HTTPS, API key","GET /v1/models","https://github.com/tashfeenahmed/freellmapi",False,False),
("Replicate","AI Model","Jalankan model gambar, video, dan suara per prediksi.","api.replicate.com","Bearer API token","Per prediksi, saldo prabayar","Akun Replicate, API token, saldo","GET /v1/account","https://replicate.com/docs/reference/http",False,False),
("fal.ai","AI Model","Model media generatif cepat lewat antrean.","queue.fal.run","Header Authorization Key","Kredit prabayar per model","Akun fal, API key, kredit","GET /v1/models/pricing?endpoint_id=fal-ai/flux/dev","https://fal.ai/docs/documentation/model-apis/pricing",False,False),
("ElevenLabs","AI Model","Suara AI dan text to speech berkualitas tinggi.","api.elevenlabs.io","Header xi-api-key","Gratis terbatas, berbayar di atasnya","Akun ElevenLabs, API key sesuai izin","GET /v1/user/subscription","https://elevenlabs.io",False,False),
]

# Anggota ditentukan oleh data layanan, bukan redaksi label autentikasi.
KEYLESS = {"bmkg-data-terbuka", "hacker-news", "openstreetmap-nominatim"}
TEST_HOST = {
    "midtrans": "api.sandbox.midtrans.com",
    "doku": "api-sandbox.doku.com",
    "falai": "api.fal.ai",
}
INSTANCE = {"waha-whatsapp", "upstash-redis", "n8n", "freellmapi-self-hosted"}
NOMINATIM = "openstreetmap-nominatim"
INSTINCT_OFFICIAL = {"slack", "notion", "linear", "github"}
INSTINCT_NOTES = json.loads((ROOT / "instinct-notes.json").read_text(encoding="utf-8"))
URL_CRED = {"telegram-bot"}
CHECK_EXTRA = {
    "telegram-bot": " Token wajib di jalur URL. Jika URL tidak dapat disamarkan pada semua log dan galat, berhenti sebelum meminta akses.",
    "posthog": " Contoh ini hanya untuk region AS (POSTHOG_REGION=us). Jika akun di region lain, berhenti dan verifikasi host region akun sebelum melanjutkan.",
    "biteship": " Gunakan hanya key sandbox. Jangan beralih ke produksi jika tes gagal.",
    "stripe": " Gunakan hanya restricted key tes dengan izin baca saldo. Jangan beralih ke produksi jika tes gagal.",
}


def extra_notes(x):
    notes = ""
    if x["id"] in URL_CRED:
        notes += (" Khusus layanan ini kredensial memang berada di URL sesuai "
                  "dokumentasi resmi, jadi URL lengkap tidak boleh dicatat, "
                  "ditampilkan, atau dibagikan, dan jangan tempel token asli ke prompt.")
    if x["id"] == "falai":
        notes += (" Tes memakai api.fal.ai untuk harga model, sedangkan "
                  "pengiriman job memakai queue.fal.run.")
    if x["id"] == "wablas":
        notes += " Nilai rahasia Wablas formatnya token.secret, gabungan token dan secret dipisah titik."
    if x["id"] in {"posthog", "wablas"}:
        notes += " Contoh host ini khusus region atau server yang disebut, pengguna region lain wajib mengganti host sebelum tes."
    return notes


def make_prompt(x):
    first = ("1. Cek Settings > Connectors di Muse. Jika konektor resmi mencukupi, "
             "gunakan itu saja dan hentikan pemasangan custom.")
    if x["official"]:
        first += " Prioritaskan pemeriksaan ini untuk layanan tersebut."
    if x["reviewOnly"]:
        return "\n".join((
            "Tolong tinjau kelayakan penggunaan Nominatim untuk aplikasi saya.",
            "1. Tinjau saja informasi integrasi resmi di Settings > Connectors di Muse. Jangan aktifkan atau gunakan layanan.",
            f"2. Buka dan jelaskan kebijakan ini kepada saya sebelum melanjutkan. {x['docs']}",
            "3. Ini peninjauan tanpa key. Lewati halaman isian aman. Jangan buat helper "
            "pencarian generik atau memanggil server publik secara otomatis.",
            "4. Jelaskan batas total 1 permintaan/detik per aplikasi, identitas aplikasi "
            "melalui User-Agent atau Referer yang valid, atribusi OpenStreetMap, cache, "
            "kemampuan mengganti layanan, larangan pelengkapan otomatis dan pengambilan "
            "sistematis. Jangan kirim data pribadi atau rahasia.",
            "5. Tinjau kebutuhan dan kepatuhan aplikasi, termasuk tanggung jawab pengembang. "
            "Jika perlu, bahas instans sendiri atau penyedia yang mengizinkan penggunaan ini.",
            "6. Simpan ringkasan kebijakan dan sumber. Berhenti setelah peninjauan. "
            "Keputusan penggunaan ada pada pengembang yang memahami ketentuan."
        ))
    check = (f"2. Baca {x['docs']}\nMetode autentikasi yang perlu dicek ialah {x['auth']}. "
             f"Verifikasi host HTTPS untuk tes ({x['testHost']}), lingkungan, metode "
             "dan operasi baca di dokumentasi sebelum meminta akses. Jangan menebak "
             "endpoint. Jika belum jelas, berhenti dan jelaskan.")
    if x["id"] in {"midtrans", "doku"}:
        check += (" Khusus tes ini, gunakan hanya kredensial dan transaksi sandbox yang "
                  "sudah ada. Jangan beralih ke produksi jika tes gagal.")
    if x["id"] in INSTANCE:
        check += (" Minta alamat instans HTTPS milik saya tanpa rahasia dan konfirmasi "
                  "host yang tepat. Jangan gunakan teks petunjuk sebagai alamat.")
    if x["signed"]:
        check += (" Pastikan dukungan tanda tangan permintaan di jalur custom sebelum "
                  "meminta rahasia. Jika tidak didukung, berhenti, jelaskan, dan "
                  "tawarkan jalur resmi yang aman. Jangan akali.")
    check += CHECK_EXTRA.get(x["id"], "")
    if x["keyless"]:
        access = "3. API ini tanpa key. Lewati halaman isian aman dan jangan minta kredensial."
        scope = "4. Buat helper baca saja. Hormati batas akses dan atribusi sumber."
        if x["id"] == "bmkg-data-terbuka":
            scope += " Untuk data gempa, maksimal 60 permintaan/menit per IP. Cantumkan BMKG sebagai sumber."
    else:
        access = ("3. Tentukan izin paling sempit untuk membaca. Gunakan hanya halaman "
                  "isian aman Muse untuk rahasia, jangan pernah meminta key atau token di chat. "
                  "Jika penyimpanan atau penyisipan aman tidak tersedia, berhenti.")
        scope = ("4. Gunakan kredensial hanya untuk host dan lingkungan yang telah "
                 "dikonfirmasi. Jangan ikuti pengalihan ke host lain dengan kredensial. "
                 "Jangan tampilkan atau catat rahasia, termasuk dalam URL dan galat.")
    scope += extra_notes(x)
    return "\n".join((
        f"Tolong buatkan custom connector Muse untuk {x['name']}.",
        first, check, access, scope,
        f"5. Tes pertama baca saja di {x['testHost']} dengan {x['test']}. "
        "Gunakan data yang sudah ada. Tampilkan hanya ringkasan tanpa rahasia atau "
        "data pribadi. Tunggu persetujuan sebelum aksi lain.",
        "6. Simpan dokumentasi dan helper tanpa rahasia. Jangan simpan key di file mana pun."
    ))


def env_name(slug):
    return re.sub(r"[^A-Z0-9]+", "_", slug.upper()).strip("_") + "_API_KEY"


def make_neutral_prompt(x, code):
    if x["reviewOnly"]:
        return "\n".join((
            "Tolong tinjau kelayakan penggunaan Nominatim untuk aplikasi saya.",
            "1. Tinjau saja informasi integrasi resmi di platform agent saya. Jangan aktifkan atau gunakan layanan.",
            f"2. Buka dan jelaskan kebijakan ini kepada saya sebelum melanjutkan. {x['docs']}",
            "3. Ini peninjauan tanpa key. Jangan buat helper pencarian generik atau memanggil server publik secara otomatis.",
            "4. Jelaskan batas total 1 permintaan/detik per aplikasi, identitas aplikasi melalui User-Agent atau Referer yang valid, atribusi OpenStreetMap, cache, kemampuan mengganti layanan, larangan pelengkapan otomatis dan pengambilan sistematis. Jangan kirim data pribadi atau rahasia.",
            "5. Tinjau kebutuhan dan kepatuhan aplikasi, termasuk tanggung jawab pengembang. Jika perlu, bahas instans sendiri atau penyedia yang mengizinkan penggunaan ini.",
            "6. Simpan ringkasan kebijakan dan sumber. Berhenti setelah peninjauan. Keputusan penggunaan ada pada pengembang yang memahami ketentuan."
        ))
    check = (f"2. Baca {x['docs']}\nMetode autentikasi yang perlu dicek ialah {x['auth']}. "
             f"Verifikasi host HTTPS untuk tes ({x['testHost']}), lingkungan, metode "
             "dan operasi baca di dokumentasi sebelum meminta akses. Jangan menebak "
             "endpoint. Jika belum jelas, berhenti dan jelaskan.")
    if x["id"] in {"midtrans", "doku"}:
        check += " Khusus tes ini, gunakan hanya kredensial dan transaksi sandbox yang sudah ada. Jangan beralih ke produksi jika tes gagal."
    if x["id"] in INSTANCE:
        check += " Minta alamat instans HTTPS milik saya tanpa rahasia dan konfirmasi host yang tepat. Jangan gunakan teks petunjuk sebagai alamat."
    if x["signed"]:
        check += " Pastikan platform dan kode kamu mendukung tanda tangan permintaan sebelum meminta rahasia. Jika tidak didukung, berhenti, jelaskan, dan tawarkan jalur resmi yang aman. Jangan akali."
    check += CHECK_EXTRA.get(x["id"], "")
    if x["keyless"]:
        access = "3. API ini tanpa key. Jangan minta kredensial."
        scope = "4. Buat helper baca saja. Hormati batas akses dan atribusi sumber."
        if x["id"] == "bmkg-data-terbuka":
            scope += " Untuk data gempa, maksimal 60 permintaan/menit per IP. Cantumkan BMKG sebagai sumber."
    else:
        access = ("3. Tentukan izin paling sempit untuk membaca. Minta saya menyimpan rahasia sendiri di environment variable atau secret manager platform, jangan pernah meminta key atau token ditempel di chat. "
                  "Jika platform tidak punya penyimpanan rahasia yang aman atau tidak bisa menjalankan kode, berhenti dan jelaskan.")
        scope = ("4. Baca rahasia dari environment variable atau secret manager saat runtime. Jangan hardcode, commit, tampilkan, atau catat rahasia, termasuk dalam URL dan galat. "
                 "Gunakan kredensial hanya untuk host dan lingkungan yang telah dikonfirmasi. Jangan ikuti pengalihan ke host lain dengan kredensial.")
    scope += extra_notes(x)
    lines = [
        f"Tolong bantu pasang konektor {x['name']} di platform agent yang saya pakai.",
        "1. Cek dulu integrasi resmi yang tersedia di platform ini. Jika ada jalur resmi yang mencukupi, gunakan itu saja dan hentikan pemasangan custom.",
        check, access, scope,
        f"5. Tes pertama baca saja di {x['testHost']} dengan {x['test']}. Gunakan data yang sudah ada. Tampilkan hanya ringkasan tanpa rahasia atau data pribadi. Tunggu persetujuan sebelum aksi lain.",
        "6. Simpan dokumentasi dan helper tanpa rahasia. Jangan simpan key di file, repo, atau log mana pun."
    ]
    if code and x["id"] in INSTANCE:
        prefix = re.sub(r"[^A-Z0-9]+", "_", x["id"].upper()).strip("_")
        lines.append(f"Isi {prefix}_EXPECTED_HOST dari panel tepercaya termasuk port bila ada, terpisah dari {prefix}_BASE_URL. Jangan mengambilnya otomatis dari URL.")
    if code:
        lines += ["", "Contoh kode awal Python dari katalog, verifikasi lagi ke dokumentasi resmi sebelum menjalankan:", "```python", code, "```"]
    elif not x["keyless"]:
        lines += ["", f"Nama environment variable yang disarankan: {env_name(x['id'])}. "
                  "Jika layanan butuh lebih dari satu rahasia, simpan tiap rahasia di "
                  "variabel terpisah dengan nama jelas, jangan digabung kecuali "
                  "dokumentasi resmi memang meminta format gabungan."]
    return "\n".join(lines)


def make_instinct_prompt(x):
    note = INSTINCT_NOTES.get(x["id"])
    if not note:
        raise ValueError(f"{x['name']}: catatan Instinct belum ada")
    if x["reviewOnly"]:
        return "\n".join((
            "Tolong tinjau kelayakan penggunaan Nominatim untuk aplikasi saya di Instinct.",
            "1. Tinjau saja informasi integrasi resmi di Connectors Instinct bila tersedia. Jangan aktifkan atau pakai layanan.",
            f"2. Buka dan jelaskan kebijakan ini kepada saya sebelum melanjutkan. {x['docs']}",
            "3. Ini peninjauan tanpa key. Jangan buat helper pencarian generik, jangan pakai Vault, dan jangan memanggil server publik secara otomatis.",
            "4. Jelaskan batas total 1 permintaan/detik per aplikasi, identitas aplikasi melalui User-Agent atau Referer yang valid, atribusi OpenStreetMap, cache, kemampuan mengganti layanan, larangan pelengkapan otomatis dan pengambilan sistematis. Jangan kirim data pribadi atau rahasia.",
            "5. Jelaskan juga bahwa cache dan pengaturan laju butuh sistem yang terbukti bisa menyimpannya. Kalau pemakaian rutin dibutuhkan, arahkan ke instans sendiri atau penyedia berbayar.",
            "6. Tinjau kebutuhan dan kepatuhan aplikasi, termasuk tanggung jawab pengembang. Simpan ringkasan kebijakan dan sumber, lalu berhenti. Keputusan penggunaan ada pada saya.",
            f"Catatan Instinct: {note}",
        ))
    if x["id"] in INSTINCT_OFFICIAL:
        first = ("1. Layanan ini tersedia di Connectors Instinct. Sambungkan di sana lewat OAuth "
                 "dan hentikan pemasangan custom; jangan minta token.")
    else:
        first = ("1. Cek dulu Connectors di Instinct. Jika integrasi resmi mencukupi, gunakan itu saja "
                 "dan hentikan pemasangan custom.")
    check = (f"2. Baca {x['docs']}\nMetode autentikasi yang perlu dicek ialah {x['auth']}. "
             f"Verifikasi host HTTPS untuk tes ({x['testHost']}), lingkungan, metode "
             "dan operasi baca di dokumentasi sebelum meminta akses. Jangan menebak "
             "endpoint. Jika belum jelas, berhenti dan jelaskan.")
    if x["id"] in {"midtrans", "doku"}:
        check += (" Khusus tes ini, gunakan hanya kredensial dan transaksi sandbox yang "
                  "sudah ada. Jangan beralih ke produksi jika tes gagal.")
    if x["id"] in INSTANCE:
        check += (" Minta alamat instans HTTPS publik milik saya tanpa rahasia dan konfirmasi "
                  "host yang tepat. Jangan gunakan teks petunjuk sebagai alamat, dan jangan "
                  "asumsikan localhost, jaringan privat, atau tailnet bisa dijangkau Instinct.")
    if x["signed"]:
        check += (" Tanda tangan permintaan harus dihitung di endpoint publik HTTPS aman yang saya "
                  "pegang, misalnya workflow n8n atau Activepieces saya. Jika jalur itu belum ada, "
                  "berhenti dan jelaskan.")
    check += CHECK_EXTRA.get(x["id"], "")
    if x["id"] in INSTINCT_OFFICIAL:
        access = ("3. Tidak perlu key dan jangan minta token. Izin diberikan saat menyambungkan "
                  "layanan ini di Connectors Instinct.")
        scope = ("4. Gunakan integrasi yang sudah tersambung. Jangan tampilkan atau catat isi "
                 "percakapan atau data pribadi di luar ringkasan yang saya minta.")
        route = "lewat integrasi yang sudah tersambung"
    elif x["keyless"]:
        access = ("3. API ini tanpa key. Jangan minta kredensial dan jangan pakai Vault. "
                  "Panggil langsung hanya bila alat HTTP Instinct memang tersedia; kalau tidak, "
                  "berhenti dan jelaskan batasnya.")
        scope = ("4. Hormati batas laju dan atribusi sumber. Jangan ikuti pengalihan ke host lain, "
                 "dan jangan tampilkan data pribadi di luar ringkasan.")
        if x["id"] == "bmkg-data-terbuka":
            scope += " Untuk data gempa, maksimal 60 permintaan/menit per IP. Cantumkan BMKG sebagai sumber."
        route = "langsung bila alat HTTP tersedia"
    else:
        access = ("3. Tentukan izin paling sempit untuk membaca. Jangan pernah meminta key atau token "
                  "ditempel di chat. Jika Instinct menyediakan tautan atau formulir Vault dan Vault "
                  "terbukti bisa menyisipkan rahasia ke header atau tanda tangan tanpa membuka nilainya, "
                  "pakai jalur itu. Jika tidak terbukti, key tinggal di endpoint publik HTTPS yang saya "
                  "pegang, misalnya workflow n8n atau Activepieces milik saya, lalu Instinct memanggil "
                  "endpoint itu. Alternatifnya saya "
                  "masuk lewat browser dan Vault hanya mengisi login tersimpan. Jika tidak ada jalur aman "
                  "yang terbukti, berhenti dan minta cara aman, jangan akali.")
        scope = ("4. Gunakan kredensial hanya untuk host dan lingkungan yang telah dikonfirmasi. "
                 "Jangan ikuti pengalihan ke host lain dengan kredensial. Jangan tampilkan atau catat "
                 "rahasia, termasuk dalam URL dan galat. Endpoint yang memegang key harus punya "
                 "autentikasi dan izin sempit, terutama untuk pembayaran atau penghapusan data.")
        route = "lewat jalur aman yang terbukti"
    scope += extra_notes(x)
    return "\n".join((
        f"Tolong pasang konektor {x['name']} di Instinct saya.",
        first, check, access, scope,
        f"5. Tes pertama baca saja di {x['testHost']} dengan {x['test']}, {route}. "
        "Gunakan data yang sudah ada. Tampilkan hanya ringkasan tanpa rahasia atau "
        "data pribadi. Tunggu persetujuan sebelum aksi lain.",
        "6. Jangan asumsikan Instinct punya proses persisten atau URL penerima webhook. "
        "Kerja berulang jadi pemeriksaan terjadwal bila Instinct mendukung jadwal; kalau tidak, "
        "jelaskan batasnya. Simpan dokumentasi tanpa rahasia dan jangan simpan key di file mana pun.",
        f"Catatan Instinct: {note}",
    ))


# Auth eksplisit per layanan terverifikasi, jangan turunkan dari redaksi label UI.
BEARER = frozenset("""
slack stripe biteship resend turso supabase neon upstash-redis notion airtable
todoist github cloudflare vercel botkeep altare freestyle prized posthog sentry
meta-graph whatsapp-cloud-api openai-api groq openrouter amd-token-lab fortytwo
freellmapi-self-hosted replicate
""".split())
TOKEN_HEADERS = {
    "waha-whatsapp": "X-Api-Key", "fonnte": "Authorization",
    "rajaongkir": "key", "pinecone": "Api-Key", "n8n": "X-N8N-API-KEY",
    "linear": "Authorization", "e2b": "X-API-Key", "instabox": "X-API-Key",
    "claude-api": "x-api-key", "gemini-api": "x-goog-api-key",
    "youtube-data-api": "x-goog-api-key", "elevenlabs": "xi-api-key",
}
VERSION_HEADERS = {
    "notion": ("Notion-Version", "2022-06-28"),
    "pinecone": ("X-Pinecone-Api-Version", "2026-10"),
    "claude-api": ("anthropic-version", "2023-06-01"),
}
POST_READ = {
    "slack": ("/api/auth.test", {}),
    "fonnte": ("/device", {}),
    "linear": ("/graphql", {"query": "query { viewer { id } }"}),
}


def make_code_example(x):
    """Contoh baca Python stdlib, hanya metode dan autentikasi yang dikenal."""
    if x["reviewOnly"] or x["signed"]:
        return None
    m = re.match(r"^(GET|POST) (/\S+)", x["test"])
    if not m:
        return None
    method, path = m.groups()
    slug = x["id"]
    if slug == "telegram-bot":
        if path != "/bot<token>/getMe":
            return None
    elif slug in {"whatsapp-cloud-api", "midtrans"}:
        pass  # placeholder ID divalidasi ketat di bawah
    elif not re.fullmatch(r"/[A-Za-z0-9_./?&=+%~,@-]*", path) or path.startswith("//"):
        return None
    if method == "POST" and POST_READ.get(slug, (None,))[0] != path:
        return None
    if method == "GET" and slug in POST_READ:
        return None
    env = env_name(slug)
    headers = ['"User-Agent": "connector-catalog-example/1.0"']
    setup = []
    url_expr = repr("https://" + x["testHost"] + path)
    if slug in INSTANCE:
        prefix = re.sub(r"[^A-Z0-9]+", "_", slug.upper()).strip("_")
        setup += [
            '# Isi EXPECTED_HOST dari panel tepercaya, termasuk port bila ada.',
            f'raw = os.environ["{prefix}_BASE_URL"]',
            f'expected = os.environ["{prefix}_EXPECTED_HOST"].lower()',
            r'if not raw.isascii() or re.search(r"[\x00-\x20\x7f\\?#@%]", raw):',
            '    raise ValueError',
            'u = urllib.parse.urlsplit(raw)',
            'if (u.scheme != "https" or not u.hostname or u.netloc.lower() != expected',
            '        or not re.fullmatch(r"[a-z0-9.-]+(?::[0-9]+)?", expected)',
            '        or u.port == 0 or ".." in u.path.split("/") or "." in u.path.split("/")',
            '        or not re.fullmatch(r"[A-Za-z0-9_./~-]*", u.path)):',
            '    raise ValueError',
        ]
        if slug == "upstash-redis":
            setup += ['if not u.hostname.endswith(".upstash.io") or u.path.strip("/"):',
                      '    raise ValueError']
            path = "/ping"
        url_expr = f'raw.rstrip("/") + {path!r}'
    if not x["keyless"]:
        setup += [f'key = os.environ["{env}"]',
                  'if not key or not key.isascii() or not key.isprintable() or " " in key:',
                  '    raise ValueError']
    if slug == "posthog":
        setup += ['if os.environ["POSTHOG_REGION"].lower() != "us":', '    raise ValueError']
    if slug == "stripe":
        setup += ['if not key.startswith("rk_test_"):', '    raise ValueError']
    if slug == "biteship":
        setup += ['if not key.startswith("biteship_test."):', '    raise ValueError']
    if slug == "whatsapp-cloud-api":
        setup += ['phone_id = os.environ["WHATSAPP_CLOUD_API_PHONE_NUMBER_ID"]',
                  'if not re.fullmatch(r"[0-9]+", phone_id):', '    raise ValueError']
        url_expr = '"https://graph.facebook.com/v21.0/" + phone_id'
    if slug == "midtrans":
        setup += ['order_id = os.environ["MIDTRANS_ORDER_ID"]',
                  'if not re.fullmatch(r"[A-Za-z0-9._~-]+", order_id):', '    raise ValueError']
        url_expr = '"https://api.sandbox.midtrans.com/v2/" + urllib.parse.quote(order_id, safe="") + "/status"'
    if x["keyless"]:
        if slug not in {"bmkg-data-terbuka", "hacker-news"}:
            return None
    elif slug == "telegram-bot":
        setup += ['# Token wajib di jalur URL. Berhenti bila URL dapat terekam di log.',
                  'if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", key):',
                  '    raise ValueError']
        url_expr = '"https://api.telegram.org/bot" + key + "/getMe"'
    elif slug in BEARER:
        headers.append('"Authorization": "Bearer " + key')
    elif slug in TOKEN_HEADERS:
        headers.append(f'"{TOKEN_HEADERS[slug]}": key')
    elif slug in {"xendit", "midtrans", "kaggle"}:
        pair = 'key + ":"' if slug in {"xendit", "midtrans"} else 'os.environ["KAGGLE_USERNAME"] + ":" + key'
        setup.append(f'auth = base64.b64encode(({pair}).encode()).decode("ascii")')
        headers.append('"Authorization": "Basic " + auth')
    elif slug == "wablas":
        setup += ['# WABLAS_API_KEY harus memuat gabungan token.secret_key.',
                  'if not re.fullmatch(r"[^.]+\\.[^.]+", key):', '    raise ValueError']
        headers.append('"Authorization": key')
    elif slug == "falai":
        headers.append('"Authorization": "Key " + key')
    else:
        return None
    if slug in VERSION_HEADERS:
        name, value = VERSION_HEADERS[slug]
        headers.append(f'"{name}": "{value}"')
    body = "None"
    if method == "POST":
        body = f"json.dumps({POST_READ[slug][1]!r}).encode()"
        headers.append('"Content-Type": "application/json"')
    intro = "Tanpa key." if x["keyless"] else "Simpan rahasia di environment variable."
    lines = [
        f"# Tes baca {x['name']}. {intro}",
        "import base64, json, os, re, urllib.error, urllib.parse, urllib.request",
        "from http.client import HTTPException",
        "",
        "class NoRedirect(urllib.request.HTTPRedirectHandler):",
        "    def redirect_request(self, *args):",
        "        raise RuntimeError",
        "",
        "try:",
    ]
    lines += ["    " + line for line in setup]
    lines += [f"    req = urllib.request.Request({url_expr}, data={body}, method='{method}', headers={{"]
    lines += [f"        {h}," for h in headers]
    lines += [
        "    })",
        "    with urllib.request.build_opener(NoRedirect()).open(req, timeout=20) as resp:",
        "        raw_data = resp.read(2_097_153)",
        "        if len(raw_data) > 2_097_152:",
        "            raise ValueError",
        "        data = json.loads(raw_data)",
    ]
    checks = {
        "slack": 'data.get("ok") is True',
        "telegram-bot": 'data.get("ok") is True',
        "linear": 'not data.get("errors") and ((data.get("data") or {}).get("viewer") or {}).get("id")',
        "cloudflare": 'data.get("success") is True and (data.get("result") or {}).get("status") == "active"',
        "wablas": 'data.get("status") is True',
        "upstash-redis": 'data.get("result") == "PONG"',
    }
    if slug == "fonnte":
        lines += [
            '        ok = data.get("status") is True',
            '        state = data.get("device_status") if ok else None',
            '        print("status", ok, "device_status", state if state in ("connect", "disconnect") else "tidak diketahui")',
            '        if not ok:',
            '            raise SystemExit(1)',
        ]
    elif slug in checks:
        lines += [f'        if not ({checks[slug]}):',
                  '            raise SystemExit("Tes baca gagal. Periksa izin dan hasil API.")',
                  '        print("Tes baca berhasil.")']
    else:
        lines += [
            '        if isinstance(data, dict) and (data.get("error") or data.get("errors")',
            '                or any(data.get(k) is False for k in ("ok", "success", "status"))):',
            '            raise SystemExit("API melaporkan kegagalan.")',
            '        print("HTTP", resp.status, "JSON diterima. Verifikasi hasil sesuai dokumentasi.")',
        ]
    lines += [
        "except urllib.error.HTTPError as e:",
        "    raise SystemExit(f'HTTP {e.code}. Periksa izin dan dokumentasi.') from None",
        "except (KeyError, ValueError, TypeError, AttributeError, OSError, HTTPException, RuntimeError):",
        "    raise SystemExit('Tes dihentikan. Periksa konfigurasi, koneksi, pengalihan dan respons JSON hingga 2 MiB.') from None",
    ]
    return "\n".join(lines)


def catalog(rows):
    items, seen = [], set()
    for n, row in enumerate(rows, 1):
        if len(row) != 11 or any(type(v) is not bool for v in row[9:]):
            raise ValueError(f"Baris {n}: perlu 9 teks dan 2 boolean")
        if any(not isinstance(v, str) or not v.strip() or v != v.strip()
               or re.search(r"[\x00-\x1f\x7f\u2014]", v) for v in row[:9]):
            raise ValueError(f"Baris {n}: periksa teks")
        name, cat, desc, host, auth, cost, needs, test, docs, official, signed = row
        # Pertahankan ID yang sudah dipublikasikan, termasuk tanda hubung ganda.
        slug = name.lower().replace(' ', '-').replace('+', '').replace('.', '')
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug) or slug in seen:
            raise ValueError(f"Baris {n}: ID kosong, tidak valid atau ganda {slug!r}")
        seen.add(slug)
        if cat.casefold() == "semua":
            raise ValueError(f"{name}: kategori Semua dipakai untuk filter")
        url = urlsplit(docs)
        if (url.scheme != "https" or not url.hostname or url.netloc != url.hostname
                or not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", url.hostname)
                or re.search(r"""[\s\\<>"']""", docs)):
            raise ValueError(f"{name}: URL dokumentasi tidak valid")
        if slug not in INSTANCE and not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", host):
            raise ValueError(f"{name}: periksa host atau konfigurasi instans")
        keyless = slug in KEYLESS
        if keyless != auth.casefold().startswith("tanpa key") or (keyless and signed):
            raise ValueError(f"{name}: periksa jenis autentikasi")
        if slug in TEST_HOST and not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", TEST_HOST[slug]):
            raise ValueError(f"{name}: periksa host tes")
        if "di sandbox" in test.casefold() and slug not in TEST_HOST:
            raise ValueError(f"{name}: tetapkan host sandbox")
        item = dict(id=slug, name=name, cat=cat, desc=desc, host=host,
                    auth=auth, cost=cost, needs=needs, test=test, docs=docs,
                    official=official, signed=signed, keyless=keyless,
                    testHost=TEST_HOST.get(slug, host), reviewOnly=slug == NOMINATIM)
        item["prompt"] = make_prompt(item)
        item["promptMuse"] = item["prompt"]
        item["codeExample"] = make_code_example(item)
        item["promptNeutral"] = make_neutral_prompt(item, item["codeExample"])
        item["promptInstinct"] = make_instinct_prompt(item)
        items.append(item)
    if not items:
        raise ValueError("Katalog kosong")
    return items


def script_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def page(items, tpl):
    cats = sorted({x["cat"] for x in items})
    parts = {"__DATA__": script_json(items), "__CATS__": script_json(cats)}
    if any(tpl.count(key) != 1 for key in parts):
        raise ValueError("Setiap penanda template harus muncul tepat sekali")
    return re.sub(r"__DATA__|__CATS__", lambda m: parts[m[0]], tpl)


def browser_data(items):
    # Alias lama tetap ada pada ekspor JSON, tidak perlu digandakan di halaman.
    return [{k: v for k, v in item.items() if k != "prompt"} for item in items]


def main():
    items = catalog(C)
    out = page(browser_data(items), (ROOT / "template.html").read_text(encoding="utf-8"))
    export = json.dumps(items, ensure_ascii=False, indent=1) + "\n"
    (ROOT / "index.html").write_text(out, encoding="utf-8")
    (ROOT / "connectors.json").write_text(export, encoding="utf-8")
    print(len(items), "konektor,", len({x["cat"] for x in items}), "kategori")


if __name__ == "__main__":
    main()
