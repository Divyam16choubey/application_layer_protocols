"""HTTPS Client – Connects to HTTPS server using ssl (unverified for self-signed certs)."""
import socket, ssl, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("HTTPS-Client")
HOST, PORT = "127.0.0.1", 4443

def send_get_request(host=HOST, port=PORT, path="/"):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE  # accept self-signed
    raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        log.info(f"Connecting to {host}:{port} over TLS ...")
        s = ctx.wrap_socket(raw, server_hostname=host)
        s.connect((host, port))
        log.info(f"TLS version: {s.version()}")
        s.sendall(f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nConnection: close\r\n\r\n".encode())
        resp = b""
        while True:
            chunk = s.recv(4096)
            if not chunk: break
            resp += chunk
        log.info("Response received:")
        print("=" * 60 + "\n" + resp.decode("utf-8", errors="replace") + "\n" + "=" * 60)
    except ConnectionRefusedError:
        log.error(f"Connection refused. Is the HTTPS server running on {host}:{port}?")
    except Exception as e: log.error(f"Client error: {e}")
    finally: raw.close()

if __name__ == "__main__": send_get_request()
