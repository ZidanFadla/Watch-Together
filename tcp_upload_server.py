import json
import os
import socket
import struct
import threading
from pathlib import Path

from werkzeug.utils import secure_filename


class TcpUploadServer:
    def __init__(self, host, port, upload_dir):
        self.host = host
        self.port = port
        self.upload_dir = Path(upload_dir)
        self._thread = None
        self._ready = threading.Event()

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()
        self._ready.wait(timeout=3)

    def _serve(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((self.host, self.port))
            server.listen(20)
            self._ready.set()
            print(f"[TCP] Upload server listening on {self.host}:{self.port}")
            while True:
                conn, addr = server.accept()
                thread = threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True)
                thread.start()

    def _handle_client(self, conn, addr):
        with conn:
            try:
                header_size_raw = _read_exact(conn, 8)
                header_size = struct.unpack("!Q", header_size_raw)[0]
                header = json.loads(_read_exact(conn, header_size).decode("utf-8"))

                original_name = header.get("filename", "upload.bin")
                filename = secure_filename(original_name) or "upload.bin"
                expected_size = int(header.get("size", 0))
                target = self._unique_path(filename)

                received = 0
                with open(target, "wb") as output:
                    while received < expected_size:
                        chunk = conn.recv(min(1024 * 1024, expected_size - received))
                        if not chunk:
                            break
                        output.write(chunk)
                        received += len(chunk)

                if received != expected_size:
                    target.unlink(missing_ok=True)
                    response = {"ok": False, "error": "file tidak terkirim lengkap"}
                else:
                    response = {"ok": True, "filename": target.name, "size": received}
            except Exception as exc:
                response = {"ok": False, "error": str(exc)}

            encoded = json.dumps(response).encode("utf-8")
            conn.sendall(struct.pack("!Q", len(encoded)) + encoded)

    def _unique_path(self, filename):
        path = self.upload_dir / filename
        if not path.exists():
            return path

        stem = path.stem
        suffix = path.suffix
        counter = 1
        while True:
            candidate = self.upload_dir / f"{stem}_{counter}{suffix}"
            if not candidate.exists():
                return candidate
            counter += 1


def send_file_via_tcp(host, port, file_storage):
    filename = secure_filename(file_storage.filename or "upload.bin") or "upload.bin"
    file_storage.stream.seek(0, os.SEEK_END)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)

    header = json.dumps({"filename": filename, "size": size}).encode("utf-8")

    with socket.create_connection((host, port), timeout=20) as client:
        client.sendall(struct.pack("!Q", len(header)) + header)
        while True:
            chunk = file_storage.stream.read(1024 * 1024)
            if not chunk:
                break
            client.sendall(chunk)

        response_size = struct.unpack("!Q", _read_exact(client, 8))[0]
        return json.loads(_read_exact(client, response_size).decode("utf-8"))


def _read_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("koneksi terputus")
        data.extend(chunk)
    return bytes(data)
