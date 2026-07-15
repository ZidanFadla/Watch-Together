# 🎥 Watch Together — Aplikasi Video Sharing & Live Chat Multi-Protokol

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-Flask--3.0.3-green?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Protocols](https://img.shields.io/badge/Protocols-HTTP%20%7C%20TCP%20%7C%20UDP-orange)](#alur-protokol-transmisi)
[![License](https://img.shields.io/badge/License-MIT-purple)](#)

**Watch Together** adalah platform berbagi video dan ruang obrolan (live chat) interaktif berbasis web. Aplikasi ini dirancang untuk menunjukkan penerapan komunikasi jaringan client-server yang melibatkan multi-protokol (**HTTP**, **TCP**, dan **UDP**) secara efisien sesuai dengan karakteristik data yang dikirimkan.

Antarmuka (UI) aplikasi telah didesain ulang sepenuhnya menggunakan tema **Sleek Dark Minimalism** dengan performa responsif, visual modern, serta interaksi mikro yang dinamis.

---

## 🚀 Fungsionalitas Utama

- 🔑 **Autentikasi Aman Tanpa Password**: Login menggunakan email dengan kode verifikasi OTP (One-Time Password) yang dikirim via email (SMTP) atau tercatat di outbox demo.
- 📁 **Unggah Video via TCP**: Pengunggahan file video dari browser dialirkan melalui socket TCP kustom di sisi server untuk menjamin keutuhan berkas tanpa kehilangan byte data (_lossless_).
- 📺 **Streaming Video via UDP Relay**: Data video dialirkan secara cepat menggunakan protokol UDP loopback di sisi server sebelum disajikan ke web player HTML5 guna meminimalkan latensi.
- 💬 **Live Chat Real-time**: Ruang obrolan sinkron antar pengguna yang online menggunakan polling HTTP AJAX dinamis.
- 📜 **Log Server Terpadu**: Monitoring aktivitas transmisi socket secara bersih melalui konsol server dan file `logs/server.log`.

---

## 🛠️ Pemenuhan Ketentuan Tugas

Aplikasi ini **100% memenuhi semua kriteria tugas besar Pemrograman Jaringan**:

| Kriteria Tugas                                   | Implementasi dalam Aplikasi                                                                                            |
| :----------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------- |
| **Bahasa Pemrograman Bebas**                     | Menggunakan bahasa pemrograman **Python** dengan minimal dependensi eksternal.                                         |
| **Minimal Dua Proses Saling Berkomunikasi**      | Proses Client (**Web Browser**) berinteraksi dengan Proses Server (**Python Flask App**).                              |
| **Komunikasi Melalui Jaringan (TCP, UDP, HTTP)** | Menggunakan **HTTP** untuk UI & Chat, **TCP Socket** kustom untuk Upload, dan **UDP Socket** relay untuk Video Stream. |
| **Mengirim & Menerima Data dengan Baik**         | Berhasil memproses autentikasi, mengalirkan file video (upload/stream), dan bertukar pesan chat.                       |
| **Diperbolehkan Menggunakan Library Pendukung**  | Menggunakan **Flask** sebagai micro-web framework dan **python-docx** untuk pembuatan laporan.                         |

---

## 📐 Arsitektur Sistem & Alur Protokol

Aplikasi didelegasikan menjadi tiga jalur komunikasi jaringan:

```mermaid
graph TD
    classDef client fill:#282c34,stroke:#61afef,stroke-width:2px,color:#ffffff;
    classDef flask fill:#21252b,stroke:#98c379,stroke-width:2px,color:#ffffff;
    classDef tcp fill:#21252b,stroke:#e5c07b,stroke-width:2px,color:#ffffff;
    classDef udp fill:#21252b,stroke:#c678dd,stroke-width:2px,color:#ffffff;
    classDef email fill:#21252b,stroke:#e06c75,stroke-width:2px,color:#ffffff;
    classDef folder fill:#21252b,stroke:#abb2bf,stroke-width:2px,color:#ffffff;

    Browser["Web Browser (Client Process)<br><br>- HTML5 Video Player<br>- Live Chat Polling<br>- File Upload Form"]:::client
    Flask["Flask Web Server (Port 5000)<br><br>- Auth Controller (OTP)<br>- Chat Messages Memory<br>- TCP Client Connector<br>- UDP Stream Relay Handler"]:::flask
    TCPServer["TCP Upload Server (Port 9001)<br><br>- Background Thread<br>- Socket TCP Kustom<br>- Verifikasi Berkas"]:::tcp
    UDPRelay["UDP Streaming Relay (Dynamic Sockets)<br><br>- Thread Sender & Receiver<br>- Transmisi UDP Cepat<br>- Queue Buffer Data"]:::udp
    Email["SMTP Server / Outbox Log<br><br>(OTP & Notifikasi Login)"]:::email
    Uploads[("Folder uploads/<br><br>(Penyimpanan Video)")]:::folder

    Browser -->|1. HTTP Request Login/Chat| Flask
    Flask -->|2. SMTP OTP Code| Email
    Browser -->|3. Upload Video HTTP POST| Flask
    Flask -->|4. Stream via TCP Socket| TCPServer
    TCPServer -->|5. Simpan berkas video| Uploads
    Browser -->|6. Play Video HTTP GET| Flask
    Flask -->|7. Trigger UDP stream thread| UDPRelay
    Uploads -->|8. Read file chunks| UDPRelay
    UDPRelay -->|9. Buffer Queue data| Flask
    Flask -->|10. HTTP Chunked Stream| Browser
```

1. **Jalur HTTP/HTTPS (Port 5000)**: Melayani pemuatan halaman utama, autentikasi OTP, serta pengiriman & pengambilan pesan live chat (polling tiap 2 detik).
2. **Jalur TCP Socket (Port 9001)**: Flask mengalirkan byte video yang diunggah oleh pengguna menggunakan koneksi TCP client ke TCP server background thread untuk disimpan ke folder `uploads/`.
3. **Jalur UDP Socket (Port Dinamis)**: File video di-relay via soket UDP lokal (Sender ke Receiver) untuk memastikan transmisi video streaming berjalan lancar sebelum dialirkan ke browser.

---

## 🏃 Cara Menjalankan Aplikasi

### 1. Prasyarat

Pastikan Anda telah menginstal **Python 3.8+** di komputer Anda.

### 2. Instalasi Dependensi

Clone repositori ini, masuk ke direktori proyek, lalu instal pustaka pendukung:

```bash
python -m pip install -r requirements.txt python-docx
```

### 3. Konfigurasi Lingkungan (Opsional)

Secara default, aplikasi berjalan dalam **Mode Demo** (OTP email akan dicatat di konsol server dan file `outbox/emails.log`).

Jika ingin menggunakan Gmail asli untuk mengirim verifikasi OTP, buat file `.env` di folder utama proyek dan isi konfigurasi berikut:

```env
SECRET_KEY=kunci-rahasia-random
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=emailkamu@gmail.com
SMTP_PASSWORD=16_digit_app_password_gmail
SMTP_FROM=emailkamu@gmail.com
SMTP_TLS=1
```

### 4. Menjalankan Server

Eksekusi file utama aplikasi:

```bash
python app.py
```

Server akan berjalan di `http://localhost:5000` (atau `http://IP_VM:5000` jika dideploy pada Virtual Machine).

---



## 📜 Lisensi

Aplikasi ini dilisensikan di bawah **MIT License**. Silakan gunakan dan modifikasi untuk kebutuhan tugas akademis maupun proyek pribadi Anda!
