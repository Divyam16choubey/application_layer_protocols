"""SMTP Client – Sends email via raw socket SMTP conversation."""
import socket, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("SMTP-Client")
HOST, PORT = "127.0.0.1", 2525

def recv(sock): return sock.recv(4096).decode("utf-8", errors="replace").strip()

def run_client():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        log.info(f"Connecting to {HOST}:{PORT} ..."); sock.connect((HOST, PORT))
        print(f"Server: {recv(sock)}")  # 220
        sock.sendall(b"HELO localhost\r\n"); print(f"Server: {recv(sock)}")
        sender = input("From: ").strip()
        sock.sendall(f"MAIL FROM:<{sender}>\r\n".encode()); print(f"Server: {recv(sock)}")
        recipient = input("To: ").strip()
        sock.sendall(f"RCPT TO:<{recipient}>\r\n".encode()); print(f"Server: {recv(sock)}")
        sock.sendall(b"DATA\r\n"); r = recv(sock); print(f"Server: {r}")
        if r.startswith("354"):
            print("Enter message (end with '.' on a line):")
            lines = []
            while True:
                line = input()
                if line.strip() == ".": break
                lines.append(line)
            sock.sendall(("\r\n".join(lines) + "\r\n.\r\n").encode())
            print(f"Server: {recv(sock)}"); log.info("Email sent.")
        sock.sendall(b"QUIT\r\n"); print(f"Server: {recv(sock)}")
    except ConnectionRefusedError: log.error(f"Connection refused. Is SMTP server running on {HOST}:{PORT}?")
    except Exception as e: log.error(f"Client error: {e}")
    finally: sock.close()

if __name__ == "__main__": run_client()
