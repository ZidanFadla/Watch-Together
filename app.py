import logging
import mimetypes
import os
import random
import threading
from datetime import datetime
from functools import wraps

from flask import Flask, Response, flash, jsonify, redirect, render_template, request, session, url_for

from config import LOG_DIR, SECRET_KEY, TCP_HOST, TCP_PORT, UPLOAD_DIR
from emailer import send_login_notification_email, send_verification_email
from tcp_upload_server import TcpUploadServer, send_file_via_tcp
from udp_stream import stream_file_over_udp
from db import init_db, add_video, get_all_videos, add_chat_message, get_recent_chat_messages, add_log


app = Flask(__name__)
app.secret_key = SECRET_KEY

# Inisialisasi database SQLite
try:
    init_db()
    print("[DB] Database SQLite berhasil diinisialisasi.", flush=True)
except Exception as exc:
    print(f"[DB ERROR] Gagal menginisialisasi database: {exc}", flush=True)

# ==========================================
# MATIKAN LOG BAWAAN FLASK / WERKZEUG (GET, POST, 200, dll)
# ==========================================
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)  # Hanya tampilkan jika ada error fatal
# ==========================================

tcp_server = TcpUploadServer(TCP_HOST, TCP_PORT, UPLOAD_DIR)
tcp_server.start()

chat_lock = threading.Lock()
chat_messages = []


def write_server_log(event, detail):
    allowed_events = ["LOGIN_SUCCESS", "TCP_UPLOAD", "CHAT", "UDP_STREAM_START"]
    if event not in allowed_events:
        return

    os.makedirs(LOG_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {event}: {detail}"
    print(line, flush=True)
    with open(os.path.join(LOG_DIR, "server.log"), "a", encoding="utf-8") as log_file:
        log_file.write(line + "\n")

    try:
        add_log(event, detail)
    except Exception as exc:
        print(f"[DB LOG ERROR] Gagal menyimpan log ke database: {exc}", flush=True)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_email"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


@app.route("/", methods=["GET"])
def index():
    if not session.get("user_email"):
        return redirect(url_for("login"))
    return redirect(url_for("dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not email or "@" not in email:
            flash("Masukkan email yang valid.", "error")
            return render_template("login.html")

        code = f"{random.randint(100000, 999999)}"
        session["pending_email"] = email
        session["verification_code"] = code
        try:
            delivery = send_verification_email(email, code)
            if delivery == "smtp":
                flash("Kode verifikasi sudah dikirim ke Gmail.", "success")
            else:
                flash("Mode demo: kode masuk ke outbox/emails.log dan terminal server.", "success")
        except Exception as exc:
            session.pop("pending_email", None)
            session.pop("verification_code", None)
            flash(f"Gagal mengirim email: {exc}", "error")
            return render_template("login.html")
        return redirect(url_for("verify"))

    return render_template("login.html")


@app.route("/verify", methods=["GET", "POST"])
def verify():
    if not session.get("pending_email"):
        return redirect(url_for("login"))

    if request.method == "POST":
        code = request.form.get("code", "").strip()
        if code == session.get("verification_code"):
            session["user_email"] = session.pop("pending_email")
            session.pop("verification_code", None)
            client_ip = request.remote_addr or "-"
            
            # Logger Login Sukses
            write_server_log("LOGIN_SUCCESS", f"email={session['user_email']} ip={client_ip}")
            
            try:
                send_login_notification_email(session["user_email"], client_ip)
                flash("Login berhasil. Notifikasi login sudah dikirim ke email.", "success")
            except Exception as exc:
                flash(f"Login berhasil, tapi notifikasi email gagal dikirim: {exc}", "error")
            return redirect(url_for("dashboard"))
        flash("Kode verifikasi salah.", "error")

    return render_template("verify.html", email=session.get("pending_email"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Ambil video dari disk untuk mengecek jika ada video baru di luar DB
    disk_files = set()
    for name in os.listdir(UPLOAD_DIR):
        path = os.path.join(UPLOAD_DIR, name)
        if os.path.isfile(path):
            disk_files.add(name)

    # Ambil video dari database
    try:
        db_videos = get_all_videos()
    except Exception as exc:
        print(f"[DB ERROR] Gagal mengambil daftar video: {exc}", flush=True)
        db_videos = []

    db_filenames = {v["filename"] for v in db_videos}

    # Jika ada file di disk tapi tidak ada di database, daftarkan secara otomatis
    for filename in disk_files:
        if filename not in db_filenames:
            path = os.path.join(UPLOAD_DIR, filename)
            size = os.path.getsize(path)
            try:
                add_video(
                    filename=filename,
                    original_name=filename,
                    size=size,
                    uploader="system@watch.together"
                )
            except Exception as exc:
                print(f"[DB ERROR] Gagal mendaftarkan file disk '{filename}' ke database: {exc}", flush=True)
    
    # Ambil ulang setelah sinkronisasi
    try:
        db_videos = get_all_videos()
    except Exception as exc:
        pass

    videos = []
    for v in db_videos:
        path = os.path.join(UPLOAD_DIR, v["filename"])
        if os.path.isfile(path):
            videos.append({
                "name": v["filename"],
                "original_name": v["original_name"],
                "size": v["size"],
                "uploader": v["uploader"],
                "uploaded_at": v["uploaded_at"]
            })
            
    return render_template("dashboard.html", videos=videos, tcp_host=TCP_HOST, tcp_port=TCP_PORT)


@app.route("/upload", methods=["POST"])
@login_required
def upload():
    uploaded = request.files.get("video")
    if not uploaded or not uploaded.filename:
        flash("Pilih file video dulu.", "error")
        return redirect(url_for("dashboard"))

    original_name = uploaded.filename
    result = send_file_via_tcp(TCP_HOST, TCP_PORT, uploaded)
    if result.get("ok"):
        # Simpan metadata video ke database SQLite
        try:
            add_video(
                filename=result["filename"],
                original_name=original_name,
                size=result["size"],
                uploader=session["user_email"]
            )
        except Exception as exc:
            print(f"[DB ERROR] Gagal mencatat metadata video ke database: {exc}", flush=True)

        # Logger Upload Sukses via TCP
        write_server_log(
            "TCP_UPLOAD",
            f"user={session['user_email']} file={result['filename']} size={result['size']} bytes original={original_name}",
        )
        flash(f"Upload lewat TCP berhasil: {result['filename']}", "success")
    else:
        flash(f"Upload gagal: {result.get('error', 'unknown error')}", "error")
    return redirect(url_for("dashboard"))


@app.route("/watch/<path:filename>", methods=["GET"])
@login_required
def watch(filename):
    safe_name = os.path.basename(filename)
    path = os.path.join(UPLOAD_DIR, safe_name)
    if not os.path.isfile(path):
        flash("Video tidak ditemukan.", "error")
        return redirect(url_for("dashboard"))
    return render_template("watch.html", filename=safe_name)


@app.route("/chat/messages", methods=["GET"])
@login_required
def chat_messages_route():
    try:
        messages = get_recent_chat_messages(50)
    except Exception as exc:
        print(f"[DB ERROR] Gagal mengambil chat: {exc}", flush=True)
        messages = []
    return jsonify(messages)


@app.route("/chat/send", methods=["POST"])
@login_required
def chat_send():
    message = request.form.get("message", "").strip()
    if not message:
        return jsonify({"ok": False, "error": "Pesan kosong"}), 400

    try:
        entry = add_chat_message(session["user_email"], message[:300])
    except Exception as exc:
        print(f"[DB ERROR] Gagal menyimpan chat: {exc}", flush=True)
        entry = {
            "user": session["user_email"],
            "message": message[:300],
            "time": datetime.now().strftime("%H:%M"),
        }
        
    # Logger Chat via TCP
    write_server_log("CHAT", f"{entry['user']}: {entry['message']}")
    return jsonify({"ok": True, "message": entry})


@app.route("/udp-stream/<path:filename>", methods=["GET"])
@login_required
def udp_stream(filename):
    safe_name = os.path.basename(filename)
    path = os.path.join(UPLOAD_DIR, safe_name)
    if not os.path.isfile(path):
        return "Video tidak ditemukan", 404

    content_type = mimetypes.guess_type(path)[0] or "application/octet-stream"
    
    # Logger Video Stream via UDP
    write_server_log("UDP_STREAM_START", f"user={session['user_email']} file={safe_name}")
    return Response(stream_file_over_udp(path), mimetype=content_type)


if __name__ == "__main__":
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=False)