import os
import queue
import socket
import threading
import time

from config import UDP_CHUNK_SIZE, UDP_HOST, UDP_PACKET_DELAY


END_PACKET = b"__WATCH_TOGETHER_END__"


def stream_file_over_udp(path):
    packets = queue.Queue(maxsize=512)

    recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    recv_sock.bind((UDP_HOST, 0))
    recv_sock.settimeout(2)
    target = recv_sock.getsockname()

    stop = threading.Event()
    receiver = threading.Thread(target=_receive_udp, args=(recv_sock, packets, stop), daemon=True)
    sender = threading.Thread(target=_send_udp_file, args=(path, target), daemon=True)
    receiver.start()
    sender.start()

    try:
        while True:
            packet = packets.get(timeout=10)
            if packet == END_PACKET:
                break
            yield packet
    finally:
        stop.set()
        recv_sock.close()


def _send_udp_file(path, target):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        with open(path, "rb") as video:
            while True:
                chunk = video.read(UDP_CHUNK_SIZE)
                if not chunk:
                    break
                sock.sendto(chunk, target)
                time.sleep(UDP_PACKET_DELAY)
        sock.sendto(END_PACKET, target)


def _receive_udp(sock, packets, stop):
    while not stop.is_set():
        try:
            data, _addr = sock.recvfrom(UDP_CHUNK_SIZE + 1024)
        except OSError:
            break
        except socket.timeout:
            continue
        packets.put(data)
