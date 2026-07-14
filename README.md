# Watch Together TCP UDP

Aplikasi web sederhana untuk tugas socket programming:

- UI berbasis website.
- Login memakai email dan kode verifikasi.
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

## Catatan demo

Gunakan file video kecil. Format MP4/WebM lebih mudah diputar browser. Jika MP4 tertentu tidak langsung tampil, coba video MP4 lain yang sudah web-friendly atau WebM.
