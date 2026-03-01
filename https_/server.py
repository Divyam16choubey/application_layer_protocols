"""HTTPS Server – TLS-wrapped HTTP server on port 4443 using ssl.SSLContext.
Generate certs: openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
"""
import socket, ssl, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("HTTPS-Server")
HOST, PORT = "127.0.0.1", 4443
CERT_DIR = os.path.dirname(os.path.abspath(__file__))
CERT_FILE, KEY_FILE = os.path.join(CERT_DIR, "cert.pem"), os.path.join(CERT_DIR, "key.pem")

HTML_PAGE = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>HTTPS Server</title></head>
<body><h1>Hello from HTTPS Server (TLS)!</h1>
<p>Served securely over TLS on port 4443.</p></body></html>"""

def build_response(code, text, body):
    return f"HTTP/1.1 {code} {text}\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n{body}".encode()

def handle_client(sock, addr):
    try:
        data = sock.recv(4096).decode("utf-8", errors="replace")
        if not data: return
        req = data.split("\r\n")[0]; log.info(f"[{addr}] {req}")
        parts = req.split(" ")
        m, p = (parts[0] if parts else ""), (parts[1] if len(parts) > 1 else "/")
        if m == "GET" and p == "/":
            sock.sendall(build_response(200, "OK", HTML_PAGE)); log.info(f"[{addr}] → 200 OK")
        else:
            sock.sendall(build_response(404, "Not Found", "<h1>404 Not Found</h1>")); log.warning(f"[{addr}] → 404")
    except Exception as e: log.error(f"Error {addr}: {e}")
    finally: sock.close()

def start_server():
    if not os.path.isfile(CERT_FILE) or not os.path.isfile(KEY_FILE):
        log.error(f"Certificate files not found! Expected: {CERT_FILE}, {KEY_FILE}")
        log.error('Generate: openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"')
        return
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"HTTPS Server listening on https://{HOST}:{PORT}  (Ctrl+C to stop)")
        with ctx.wrap_socket(srv, server_side=True) as tls:
            while True:
                c, a = tls.accept(); log.debug(f"TLS from {a}"); handle_client(c, a)
    except KeyboardInterrupt: log.info("\nServer stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
