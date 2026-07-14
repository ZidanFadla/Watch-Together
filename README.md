# Watch Together TCP UDP

Aplikasi web sederhana untuk tugas socket programming:

- UI berbasis website.
- Login memakai email dan kode verifikasi.
- Notifikasi email setelah login berhasil.
- Live chat sederhana saat menonton video.
- Upload file lewat custom TCP socket server.
- Streaming video lewat UDP relay di sisi server.
- Client memakai browser, server bisa dijalankan di VM.

## Cara menjalankan di VM

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Buka dari client:

```text
http://IP_VM:5000
```

Contoh jika IP VM `192.168.1.10`:

```text
http://192.168.1.10:5000
```

Pastikan port `5000` dibuka di firewall VM.


## Kenapa cukup `python app.py`?

Aplikasi ini tetap memakai beberapa protokol, tetapi dibuat dalam satu proses agar mudah dijalankan di VM:

- Flask web server berjalan di port `5000` untuk UI browser.
- TCP upload server otomatis berjalan sebagai background thread di `127.0.0.1:9001`.
- UDP streaming dibuat saat user menonton video: file dikirim lewat socket UDP lokal, lalu hasilnya diteruskan ke browser.

Jadi walaupun terminalnya hanya menjalankan `python app.py`, di dalamnya tetap ada web server, TCP socket server, dan UDP socket relay.

## Log server

Log HTTP bawaan seperti `GET /chat/messages` sengaja dimatikan agar terminal tidak ramai. Terminal server hanya menampilkan log penting seperti:

- `LOGIN_SUCCESS` saat user berhasil login.
- `TCP_UPLOAD` saat user upload video melalui TCP.
- `UDP_STREAM_START` saat user mulai menonton video melalui UDP relay.
- `CHAT` saat user mengirim live chat.

Semua log penting juga tersimpan di:

```bash
logs/server.log
```

Untuk melihat log secara realtime di VM:

```bash
tail -f logs/server.log
```
## Email verifikasi

Mode paling sederhana untuk demo:

- Jalankan app tanpa konfigurasi SMTP.
- Saat login, kode verifikasi muncul di terminal server.
- Kode juga tersimpan di `outbox/emails.log`.

Mode kirim email asli, isi environment variable:

```bash
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=email@gmail.com
export SMTP_PASSWORD=app_password
export SMTP_FROM=email@gmail.com
python app.py
```

Untuk Gmail, gunakan App Password, bukan password utama akun.

### Setup Gmail di VM

1. Aktifkan 2-Step Verification di akun Gmail.
2. Buka Google Account -> Security -> App passwords.
3. Buat App Password untuk aplikasi ini.
4. Di folder project VM, buat file `.env`:

```bash
cp .env.example .env
nano .env
```

Isi seperti ini:

```env
SECRET_KEY=ganti-dengan-teks-random
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=emailkamu@gmail.com
SMTP_PASSWORD=app_password_gmail_16_digit
SMTP_FROM=emailkamu@gmail.com
SMTP_TLS=1
```

Jalankan ulang server:

```bash
python app.py
```

Saat user login, kode verifikasi akan dikirim ke alamat email yang dimasukkan di halaman login. Setelah kode benar dan login berhasil, sistem juga mengirim email notifikasi login berhasil.

## Alur protokol

Upload:

```text
Browser -> Flask HTTP form -> TCP client internal -> TCP upload server -> folder uploads/
```

Streaming:

```text
File di uploads/ -> UDP sender -> UDP receiver -> Flask Response -> browser video player
```

Browser tidak bisa membuka socket UDP langsung, jadi UDP dipakai di sisi server lalu hasilnya diteruskan ke web player.


## Live chat

Live chat tersedia di halaman `Tonton UDP`. Semua pengguna yang sedang membuka halaman nonton memakai room chat yang sama. Implementasinya dibuat sederhana dengan endpoint Flask:

- `GET /chat/messages` untuk mengambil pesan terbaru.
- `POST /chat/send` untuk mengirim pesan.

Browser mengambil pesan baru otomatis setiap 2 detik, jadi tidak perlu library tambahan.

## Catatan demo

Gunakan file video kecil. Format MP4/WebM lebih mudah diputar browser. Jika MP4 tertentu tidak langsung tampil, coba video MP4 lain yang sudah web-friendly atau WebM.

