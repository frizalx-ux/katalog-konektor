# Katalog Konektor

Agent kamu belum kenal Shopee, Tokopedia, WhatsApp toko kamu, database, atau layanan lain yang kamu pakai tiap hari? Katalog ini membantu mengenalkan mereka.

55 panduan integrasi dalam Bahasa Indonesia, 11 kategori, dari marketplace, WhatsApp, pembayaran, pengiriman, database, sampai model AI. Setiap panduan punya prompt setup yang sudah ditinjau, host resmi, izin paling sempit, dan tes pertama baca saja.

Live: https://konektor.fx-studio.web.id

## Cara paling mudah

1. Buka https://konektor.fx-studio.web.id
2. Pilih layanan, lalu pilih mode Muse atau Platform lain.
3. Tekan Salin prompt setup, tempel ke agent kamu.
4. Ikuti arahan agent. Kalau butuh API key, isi hanya di halaman isian aman atau secret manager platform kamu, jangan pernah di chat.

Tidak perlu install apa pun untuk memakai katalognya.

## Minta agent kamu yang menjalankan

Tempel satu kalimat ini ke agent yang bisa menjalankan kode:

```text
Clone repo katalog-konektor ini, jalankan python3 build.py lalu python3 tester_offline.py, dan laporkan hasilnya sebelum mengubah apa pun.
```

## Jalankan sendiri dari terminal

Butuh Python 3.10 atau lebih baru. Tidak ada dependency tambahan.

```bash
git clone https://github.com/frizalx-ux/katalog-konektor.git
cd katalog-konektor
python3 build.py
python3 uji_build.py
python3 tester_offline.py
```

`build.py` membuat ulang `index.html` dan `connectors.json` dari `template.html` dan data di `build.py`. Buka `index.html` di browser untuk melihat katalog lokal, atau deploy file statis itu ke hosting pilihanmu.

## Isi repo

- `build.py`: data 55 konektor, generator prompt Muse dan prompt netral, validasi build.
- `template.html`: tampilan katalog, satu file statis tanpa framework.
- `index.html` dan `connectors.json`: hasil build siap pakai.
- `tester_offline.py`: tester kontrak offline, simulasi request, pemeriksaan keamanan, mutation testing.
- `uji_build.py`: tes regresi build.
- `DESIGN.md`: identitas visual Archive Ledger dan Pasar Rempah Nusantara.
- `TESTER-REPORT-2026-12-26.md`: laporan pengujian katalog.

## Kejujuran klaim

Ini katalog panduan integrasi. Prompt ditinjau, host diverifikasi ke dokumentasi resmi, dan tes pertama selalu baca saja. Setiap layanan tetap butuh akun, izin, dan key kamu sendiri. Panduan yang butuh key belum terbukti dengan key pengguna, jadi katalog ini tidak mengklaim semua konektor sudah berjalan untuk semua orang. Harga dan kuota bisa berubah, cek halaman resmi tiap layanan.

Sebelum memakai prompt, cek dulu konektor resmi di platform kamu. Kalau sudah ada yang resmi dan cukup, pakai yang resmi.

## Keamanan

- Jangan tempel API key, token, atau password ke chat, issue, atau file repo.
- Minta izin paling sempit, mulai dari baca saja.
- Untuk layanan bertanda tangan atau butuh persetujuan partner, ikuti jalur resmi penyedia. Jangan akali.
- Contoh kode memakai environment variable atau secret manager, bukan secret tertulis di kode.

## Kontribusi

Usulan konektor baru diterima lewat issue atau pull request. Sertakan dokumentasi resmi, host resmi, cara autentikasi, biaya, dan tes pertama yang aman baca saja. Jangan sertakan key asli atau data pribadi.

## Lisensi

MIT. Lihat `LICENSE`.

Nama layanan, logo, dan merek dagang adalah milik pemiliknya masing masing. Repo ini tidak berafiliasi dengan penyedia layanan yang tercantum.
