# LYZNART · Explore. Learn. Play. Master!

**LYZNART** adalah website pembelajaran interaktif untuk materi **Sistem Koordinat Kartesius**, ditujukan bagi siswa **kelas VIII SMP/MTs**. Dibangun dengan **Python Flask, HTML, CSS, dan JavaScript**, serta bisa dipasang sebagai aplikasi (PWA). Website ini tetap bisa dipakai langsung lewat browser tanpa instalasi.

| | |
|---|---|
| 🌐 **Website** | **https://nurainilyzna.github.io/LYZNART-sistemkoordinatkartesius/** |
| 💻 **Repository** | https://github.com/NurainiLyzna/LYZNART-sistemkoordinatkartesius |

> **Catatan:** website di atas adalah versi statis (GitHub Pages) yang berisi materi, contoh soal, visualisasi, latihan, pre/post-test, game, XP, dan badge. **AI Tutor (Tugas Tahap 2) membutuhkan server Flask** karena API Key DeepSeek hanya boleh disimpan di server, sehingga AI Tutor dijalankan secara lokal (`python app.py` → http://127.0.0.1:5000/tutor) atau di server seperti Render. Lihat [AI Tutor (Tugas Tahap 2)](#-ai-tutor-tugas-tahap-2).

## 📌 Ringkasan Tugas Tahap 2

| Ketentuan tugas | Penerapan di LYZNART | Status |
|---|---|---|
| Integrasi DeepSeek API sebagai AI tutor, API Key aman di backend | `ai_tutor.py` + endpoint `/api/tutor`; key hanya di `.env` (tidak ikut Git), tidak pernah ke browser/log | ✅ Terpasang & teruji (key valid); uji balasan AI asli menunggu saldo akun DeepSeek |
| AI tutor membimbing bertahap, tidak langsung memberi jawaban | System prompt + konteks soal (kunci jawaban rahasia), pertanyaan bertahap, umpan balik, minta alasan | ✅ Teruji dengan mock |
| Rigorous Mathematical Thinking (RMT) sesuai materi dosen | Fase **Input – Elaborasi – Output**, kriteria MLE, diagnosis per fase, petunjuk bertahap per fase | ✅ Teruji |
| Cognitive Load (Intrinsic, Extraneous, Germane) | Level bertahap, satu langkah per layar, alasan & refleksi | ✅ Teruji |
| AI tutor adaptif | Tingkat bantuan ringan/sedang/penuh, rekomendasi soal lanjutan | ✅ Teruji |
| Mathematical Literacy | Soal kontekstual (denah sekolah, robot, perjalanan siswa A(2, 3)) | ✅ Teruji |
| Tampilan & responsif | Halaman AI Tutor, chat, bidang koordinat, indikator tahap, progres; laptop & smartphone | ✅ Teruji |
| Pengujian & GitHub | 48 tes otomatis, uji browser; commit terstruktur tanpa `.env` | ✅ |

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| 🏠 Landing page & dashboard siswa | Peta belajar, ringkasan nilai, papan peringkat XP |
| 📘 Materi lengkap | 6 bagian materi + tujuan pembelajaran + rangkuman |
| 💡 Contoh soal | 8 contoh soal dengan pembahasan langkah demi langkah |
| 🧭 Visualisasi interaktif | Mode titik, titik acuan, jarak dua titik, dan tantangan |
| ✏️ Latihan | 40 soal pilihan ganda (6 topik) dengan pembahasan |
| 📝 Pre-test & 🎓 post-test | Masing-masing 15 soal paralel |
| 🎮 4 game edukasi | Tembak Titik, Kuadran Kilat, Robot Harta Karun, Kapal Koordinat |
| ✅ Penilaian otomatis | Kunci jawaban hanya disimpan di server |
| 👤 Profil & progres | Ubah profil, avatar, riwayat aktivitas |
| 📊 Grafik hasil belajar | Pre vs post-test, riwayat latihan, skor game |
| ⭐ XP, level & badge | 7 level, 11 badge, XP anti-farming |
| 🤖 AI Tutor (Kak Lyz) | Tutor berbasis DeepSeek dengan model **Rigorous Mathematical Thinking** (fase Input–Elaborasi–Output), bantuan adaptif, soal bertingkat, bidang koordinat interaktif, petunjuk per fase, refleksi, dan progres tersimpan di database (hanya versi server) |
| 📲 PWA | Manifest, service worker, ikon, tombol **Install LYZNART**, halaman offline |

## 🗂️ Struktur Proyek

```
LYZNART/
├── app.py                 # Aplikasi Flask (rute, API, PWA)
├── ai_tutor.py            # Klien DeepSeek untuk AI Tutor (API Key hanya di server)
├── tutor_logic.py         # Logika belajar AI Tutor: fase RMT, bantuan adaptif, prompt
├── db.py                  # Database: SQLite (lokal) / PostgreSQL (online)
├── content/
│   ├── questions.py       # Bank soal latihan, pre-test, post-test
│   ├── gamify.py          # XP, level, badge, daftar game
│   └── tutor.py           # Tahapan RMT, Cognitive Load, dan soal AI Tutor
├── templates/             # Halaman HTML (Jinja2)
├── static/
│   ├── css/style.css
│   ├── js/                # main, plane, visualisasi, quiz, games, charts, hero, tutor
│   ├── icons/             # Ikon PWA
│   ├── manifest.webmanifest
│   └── sw.js              # Service worker
├── tests/
│   ├── test_app.py        # Pengujian fitur utama
│   └── test_tutor.py      # Pengujian AI Tutor (DeepSeek di-mock), RMT, adaptif, keamanan key
├── tools/
│   ├── build_static.py    # Build & publish versi GitHub Pages
│   ├── make_icons.py      # Pembuat ikon PWA
│   └── git_sync.py        # Commit & push tanpa git.exe (dulwich)
├── render.yaml            # Blueprint deployment Render
├── gunicorn.conf.py, Procfile, .python-version
├── requirements.txt, requirements-dev.txt
└── .env.example, .gitignore
```

## 💻 Menjalankan di VS Code (lokal)

1. **Buka folder** `LYZNART` di VS Code.
2. **Buat virtual environment** (sekali saja). Buka Terminal (`Ctrl + ` `):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```
   > Jika muncul error *running scripts is disabled*, jalankan dulu: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
3. **Pilih interpreter**: `Ctrl+Shift+P` → *Python: Select Interpreter* → pilih `.venv`. File `.vscode/settings.json` sudah mengaturnya otomatis.
4. **(Opsional)** salin `.env.example` menjadi `.env`.
5. **Jalankan**:
   ```powershell
   python app.py
   ```
   atau tekan **F5** (konfigurasi *LYZNART (Flask)*). Buka **http://127.0.0.1:5000**.

Secara lokal data tersimpan di `instance/lyznart.db` (SQLite) dan **tidak hilang** saat server dimatikan.

### Pengujian otomatis
```powershell
python -m unittest discover -s tests -v
```
48 tes: fitur utama, AI Tutor (DeepSeek di-mock), fase RMT, bantuan adaptif, progres database, dan keamanan API Key.

## 🌐 Website Online (GitHub Pages)

LYZNART online di **https://nurainilyzna.github.io/LYZNART-sistemkoordinatkartesius/**, gratis dengan HTTPS dari GitHub Pages (branch `gh-pages`).

Versi GitHub Pages adalah hasil build statis dari aplikasi Flask yang sama (`tools/build_static.py`). Karena tidak ada server Python di GitHub Pages:
- menu **AI Tutor tidak ditampilkan** (API Key DeepSeek tidak boleh berada di browser); AI Tutor tersedia di versi server Flask;
- saat website dibuka, pengunjung langsung melihat halaman **Masuk / Daftar**; isi website baru terbuka setelah masuk;
- akun siswa (username + kata sandi ter-hash SHA-256) dan progresnya **disimpan di browser perangkat itu** (localStorage). Satu perangkat bisa dipakai beberapa siswa dengan akun masing-masing. Data tetap ada saat halaman ditutup/dibuka ulang, tetapi tidak berpindah ke perangkat/browser lain;
- penilaian, XP, level, badge, dan grafik dihitung langsung di browser (`static/js/local.js`).

**Memperbarui website online** setelah mengubah kode:
```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests          # pastikan semua tes lolos
python tools/git_sync.py "Pesan perubahan"     # simpan kode ke branch main
python tools/build_static.py --deploy          # build + publish ke GitHub Pages (±1 menit)
```

## 🌐 Alternatif: Deployment dengan Server Flask (Render)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/NurainiLyzna/LYZNART-sistemkoordinatkartesius)

Render menjalankan Flask dengan Gunicorn dan HTTPS otomatis. File `render.yaml` sekaligus membuat **database PostgreSQL Render** (`lyznart-db`), sehingga akun dan progres siswa **tidak hilang saat aplikasi restart atau di-deploy ulang**. Tidak ada isian manual.

1. Klik tombol **Deploy to Render** di atas, lalu login dengan akun GitHub.
2. Izinkan Render mengakses repository `LYZNART-sistemkoordinatkartesius`.
3. Klik **Apply**. Tunggu ±5 menit sampai status **Live**.
4. Render memberi alamat seperti `https://<nama-layanan>.onrender.com`. *(Saat ini LYZNART belum di-deploy ke Render, jadi belum ada alamat server online.)*
5. Cek kesehatan: `https://<nama>.onrender.com/healthz` harus menampilkan `"db": "PostgreSQL"`.

> **Catatan paket gratis Render:** web service "tidur" setelah ±15 menit tanpa pengunjung (akses pertama ±30–60 detik), dan database gratis berlaku **30 hari**. Agar data permanen, upgrade database ke paket berbayar di Render, atau ganti `DATABASE_URL` dengan PostgreSQL gratis permanen seperti Neon (https://neon.tech).

### Memperbarui website
`autoDeploy: true` sudah aktif. Setiap push ke branch `main` akan otomatis di-deploy ulang oleh Render.

```powershell
# dengan git biasa
git add . ; git commit -m "Perbarui materi" ; git push

# jika git.exe diblokir Windows (Application Control)
python tools/git_sync.py "Perbarui materi"
```

## 🔐 Environment Variables

| Variabel | Fungsi |
|---|---|
| `SECRET_KEY` | Kunci sesi login (wajib di production) |
| `DATABASE_URL` | URL PostgreSQL; kosong = SQLite lokal |
| `FLASK_ENV` | `production` di server |
| `PORT` | Port server (diatur otomatis oleh Render) |
| `DEEPSEEK_API_KEY` | API Key DeepSeek untuk AI Tutor. **Hanya di server** (`.env` lokal / dashboard Render), tidak pernah dikirim ke browser |
| `DEEPSEEK_MODEL` | Model DeepSeek (bawaan `deepseek-flash`) |
| `DEEPSEEK_BASE_URL`, `DEEPSEEK_TIMEOUT` | Opsional: URL API (bawaan `https://api.deepseek.com`) dan batas waktu (detik) |
| `AI_TUTOR_MOCK` | `1` = mode mock untuk uji coba tanpa memanggil DeepSeek |

> AI Tutor hanya berjalan pada versi server Flask (lokal / Render). Versi GitHub Pages tidak punya backend, sehingga tidak bisa menyimpan API Key secara aman.

## 🤖 AI Tutor (Tugas Tahap 2)

Halaman **`/tutor`** (menu *AI Tutor*, wajib masuk, hanya versi server Flask).

### Mengaktifkan DeepSeek
1. Salin `.env.example` menjadi `.env`, lalu isi `DEEPSEEK_API_KEY=` (dari https://platform.deepseek.com/api_keys).
2. Jalankan `python app.py`, lalu buka `/tutor`. Label di kepala chat menunjukkan mode: **DeepSeek**, **mode uji coba** (`AI_TUTOR_MOCK=1`), atau **tidak aktif** (key kosong).
3. Di Render: isi `DEEPSEEK_API_KEY` di dashboard (*Environment*); `render.yaml` sudah menyiapkan variabelnya tanpa nilai.

Endpoint: `POST https://api.deepseek.com/chat/completions` (format resmi DeepSeek), model bawaan `deepseek-flash`. Key hanya dibaca di server, tidak pernah dikirim ke browser, ditulis ke log, atau muncul di pesan error.

### Rigorous Mathematical Thinking (RMT)
Acuan: ringkasan materi dosen atas buku Kinard & Kozulin, *Rigorous Mathematical Thinking*. Urutan fase dipilih bersama dari Bab 4.3/5.2/5.4.

| Unsur RMT (sumber) | Penerapan di LYZNART |
|---|---|
| Fase fungsi kognitif **Input – Elaborasi – Output** (Bab 4.3; pilar RMT Bab 5.2) | Indikator tahap di atas soal; AI diberi arahan & indikator fase yang sedang aktif |
| Diagnosis fase yang mengalami kendala (Bab 5.4) | Jawaban salah dipetakan ke fase yang *kemungkinan* bermasalah: tanda/arah → Input, besar perubahan → Elaborasi, urutan (x, y) tertukar → Output; AI diminta mengonfirmasi, bukan memastikan |
| Menghindari *trial-and-error* (fungsi Output, Bab 4.3) | 3 jawaban salah dalam 90 detik → siswa diajak berhenti menebak; AI diberi tahu |
| Asesmen dinamis, petunjuk bertahap saat tes / format *cake* (Bab 3.3) | Petunjuk ke-1/2/3 = petunjuk fase Input/Elaborasi/Output, dibuka satu per satu |
| Kriteria MLE: intensionalitas & resiprositas, transendensi, makna (Bab 4.2) | Peran Kak Lyz di system prompt; tantangan "melampaui soal" saat siswa tampak menguasai |
| Pertanyaan terpimpin & dialog reflektif; metakognisi (Bab 5.4) | AI tidak memberi jawaban akhir, selalu bertanya balik; kolom alasan & refleksi |
| Bidang koordinat sebagai alat psikologis; jembatan konteks nyata ↔ abstraksi (Bab 1.5, 5.3) | Bidang koordinat interaktif; soal kontekstual (literasi matematika) |
| Konsep sehari-hari → konsep ilmiah (Bab 3.3, 5.3) | AI mulai dari pengalaman siswa lalu ke istilah absis, ordinat, sumbu, kuadran |

Fase berpindah maju saat siswa membuka petunjuk fase berikutnya atau saat AI menandai fase (`[[FASE:…]]`, dihapus sebelum ditampilkan); mundur ke fase hasil diagnosis bila jawaban salah; Output tuntas setelah jawaban benar **dan** siswa menjelaskan alasannya.

### Cognitive Load (terpisah dari RMT)
- **Intrinsic:** Level 1 (dasar) → 2 (pergeseran/titik acuan) → 3 (kontekstual); level terbuka bertahap; tingkat bantuan adaptif (ringan/sedang/penuh) dari jumlah percobaan, petunjuk, indikasi bingung/coba-coba.
- **Extraneous:** satu soal & satu petunjuk dalam satu waktu, balasan AI ≤ ±120 kata, chat dimulai ulang tiap soal, penjelasan tahap disembunyikan di panel lipat.
- **Germane:** kolom alasan (dikirim ke AI), refleksi tertulis, rekomendasi soal kontekstual, pembahasan lanjutan.

### Bantuan adaptif
Setelah soal selesai: benar dengan ≤ 1 percobaan dan ≤ 1 petunjuk → disarankan soal lebih sulit/kontekstual; selain itu → penguatan di level yang sama atau soal non-kontekstual dulu. Ini indikasi dari data interaksi, bukan diagnosis kemampuan yang pasti.

### Data
Tabel `tutor_progress` (dibuat otomatis): percobaan, diagnosis terakhir, status benar, dan petunjuk dicatat oleh server; browser hanya boleh menyimpan refleksi dan fase. Ringkasan tampil di dashboard.

### Status pengujian & yang belum tersedia
- **DeepSeek:** API Key sudah valid dan diterima server DeepSeek (model `deepseek-flash` tersedia), tetapi saldo akun masih kosong sehingga chat ditolak dengan *402 insufficient balance*; aplikasi menampilkan pesan "Kuota AI tutor sedang habis". **Uji balasan AI asli** (bimbingan bertahap, tidak membocorkan jawaban, penanda fase) **menunggu saldo/kuota akun DeepSeek**; sampai saat itu perilaku chat diuji dengan mock.
- **Online:** AI Tutor belum tersedia di website online karena versi server (Render) belum di-deploy.
- Soal garis sejajar/tegak lurus dan jarak dua titik (perlu jenis jawaban selain satu titik).

## 📐 Cakupan Materi

1. Bidang Kartesius: sumbu-x, sumbu-y, titik asal, absis, ordinat
2. Kuadran I–IV dan titik pada sumbu
3. Posisi titik terhadap sumbu-x dan sumbu-y (|y| dan |x|)
4. Posisi titik terhadap titik asal dan titik acuan (x − p, y − q), pergeseran titik
5. Garis sejajar, tegak lurus, dan memotong sumbu
6. Jarak dua titik (mendatar, tegak, Pythagoras) dan bangun datar pada bidang koordinat

---
© 2026 LYZNART · Explore. Learn. Play. Master!
