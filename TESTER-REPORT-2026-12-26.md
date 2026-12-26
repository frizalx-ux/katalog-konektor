# Tester 55 konektor katalog fx-studio, 2026-12-26

Perintah fx 09:18 WIB: launch publish segera setelah pastikan semua
konektor berjalan baik, jangan launch tapi ada yang zonk. Setting
Instagram sudah dicek semalam dan aman, dicatat beres.

## Metode
Tiga jalur paralel, tanpa key orang, tanpa POST uji:
1. Jaringan: DNS, TLS, docs URL, satu GET read-only tanpa auth per
   endpoint konkret. Detail tester-network-2026-12-26.md/.json
2. Statis: compile 42 contoh kode awal, konsistensi host/auth/endpoint
   data vs prompt Muse vs prompt netral vs kode. Detail
   tester-static-2026-12-26.md
3. Kesiapan launch homepage, Threads, blog. Detail
   launch-readiness-2026-12-26.md

## Hasil jaringan
- LOLOS-TANPA-KEY 3: Hacker News 200 list 500 item, BMKG 200 gempa
  M5.9 26 Des 04:52 WIB, Kaggle datasets list 200 publik (operasi akun
  tetap butuh key).
- HIDUP-BUTUH-KEY 34: route menjawab penolakan auth 401/403/400.
  Ini bukti host dan route hidup, BUKAN bukti jalan penuh dengan key asli.
- CURIGA-ZONK 0: tidak ada DNS/TLS gagal, tidak ada endpoint GET
  konkret 404.
- TIDAK-BISA-DITES 18: self-hosted WAHA/Upstash/n8n/FreeLLMAPI,
  signed partner, POST-only Fonnte/Slack/Linear, templated butuh ID
  WhatsApp Cloud/Telegram/Midtrans/DOKU, Nominatim reviewOnly,
  enam entri tanpa path konkret saat tes (sudah diperbaiki di bawah).

## Fix diterapkan sesudah tester
- Notion: header Notion-Version hilang dari contoh kode, ditambah.
- Botkeep, Altare, InstaBox, Freestyle, Prized: test prosa diganti
  endpoint konkret terverifikasi dari connector kita sendiri
  (GET /api/v1/developer/workloads, GET /api/openapi.json,
  GET /v1/machines, GET /v5/vms, GET /api/v1/me). Altare host
  console.altare.gg terkonfirmasi API-nya, docs jadi openapi.json.
- WhatsApp Cloud dan Midtrans: contoh kode dengan env ID, sandbox
  Midtrans. Contoh kode sekarang 49, tanpa kode tinggal 6: 4 signed,
  Simular MCP, Nominatim reviewOnly.
- BASE_URL instans wajib https, contoh kode menangkap URLError,
  RuntimeError, ValueError, User-Agent generik.
- Telegram dan YouTube: pengecualian kredensial di URL di kedua prompt,
  placeholder {bot_token}.
- Prompt netral tanpa kode menyebut nama env dan rahasia terpisah.
- PostHog/Wablas region dan format token.secret dijelaskan, fal.ai
  dua host dijelaskan.
- Docs AMD Token Lab ke notebooks.amd.com/tokenlab (URL lama 404),
  Fortytwo ke docs.fortytwo.network/docs/chat-completions.
- uji_build.py 8/8 lulus, assert baru Notion, https BASE_URL, exception,
  URL credential. HTML 380982 byte.

## Belum beres, jujur
- Diskusi ChatGPT metode tester belum terkirim: subagent tidak bisa
  browser. Paket siap di CHATGPT-TESTER-METHOD-2026-12-26.md, parent
  kirim ke ChatGPT Plus, nilai apply/adjust/discard, simpan learning.
- Deploy fix ini beres: shell index.html 25775 byte plus data-1..6.js
  diupload terpisah lewat Vercel upload_file, deployment production
  dpl_EcvyD8uTdQhy5J4tghTP7hWYwfGN READY, alias
  konektor.fx-studio.web.id, UID tujuh file deployment cocok SHA1
  lokal. Fetch teks sandbox ke domain kena 403 seperti sebelumnya,
  bukan bukti down, fx refresh ponsel tetap tes penentu visual.
- Launch homepage/Threads/blog BELUM publish, menunggu diskusi
  ChatGPT metode tester dan pilihan font headline fx.
  Urutan dan risiko di launch-readiness-2026-12-26.md. Threads draft
  perlu general gate dan link di seed, blog katalog perlu pilihan fx
  menggantikan rotasi 19:05.
- 34 HIDUP-BUTUH-KEY dan 18 TIDAK-BISA-DITES tidak boleh diklaim
  terverifikasi jalan penuh di publik. Kalimat jujur: prompt ditinjau,
  host terverifikasi, tes baca dulu, tiap layanan butuh akun dan key
  masing masing.
- Docs ElevenLabs dan WhatsApp Cloud masih homepage, deep link resmi
  tidak ketemu di pencarian hari ini, tidak ditebak.

## Diskusi ChatGPT metode tester, dinilai Muse 2026-12-26
Apply: tester lokal berbasis kontrak dokumentasi, simulasi request,
validasi respons, keamanan, mutation testing. Adjust: klasifikasi bukti
jaringan lama tetap, gate offline tidak menaikkan status apa pun.
Discard: klaim semua konektor berfungsi dan label terverifikasi untuk
entri butuh key, signed partner, self-hosted, reviewOnly.

Tester: tester_offline.py, tanpa jaringan dan tanpa key asli.
Hasil: 55 konektor, 110 prompt (Muse dan netral), 49 contoh kode,
245 simulasi (sukses dict, list, 401, JSON rusak, redirect ditolak),
kontrak host/metode/path/docs/prompt, AST keamanan (timeout, NoRedirect,
tanpa eval/subprocess/print secret/secret hardcoded), mutation testing
12/12 terbunuh. uji_build.py 8/8 lulus. Gate offline PASS.

Gate launch jujur: katalog boleh launch sebagai panduan integrasi
setelah gate offline ini, dengan kalimat prompt ditinjau, host
terverifikasi, tes baca dulu, tiap layanan butuh akun dan key masing
masing. Klaim semua berfungsi TIDAK boleh: 34 HIDUP-BUTUH-KEY dan 18
TIDAK-BISA-DITES belum terbukti dengan key pengguna. Launch publik
belum jalan, menunggu fx pilih warna dan setuju cakupan klaim ini.
