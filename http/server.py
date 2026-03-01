"""HTTP Server – Raw socket server on port 8080. Handles GET requests, returns HTML."""
import socket, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("HTTP-Server")
HOST, PORT = "127.0.0.1", 8080

HTML_PAGE = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>HTTP Server</title></head>
<body><h1>Hello from Raw-Socket HTTP Server!</h1>
<p>Served using Python raw sockets on port 8080.</p></body></html>"""

def build_response(code, text, body):
    r = f"HTTP/1.1 {code} {text}\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n{body}"
    return r.encode()

def handle_client(sock, addr):
    try:
        data = sock.recv(4096).decode("utf-8", errors="replace")
        if not data: return
        req_line = data.split("\r\n")[0]
        log.info(f"[{addr}] {req_line}")
        parts = req_line.split(" ")
        method, path = (parts[0] if parts else ""), (parts[1] if len(parts) > 1 else "/")
        if method == "GET" and path == "/":
            sock.sendall(build_response(200, "OK", HTML_PAGE))
            log.info(f"[{addr}] → 200 OK")
        else:
            sock.sendall(build_response(404, "Not Found", "<h1>404 Not Found</h1>"))
            log.warning(f"[{addr}] → 404 ({method} {path})")
    except Exception as e:
        log.error(f"Error {addr}: {e}")
    finally:
        sock.close()

def start_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"HTTP Server listening on http://{HOST}:{PORT}  (Ctrl+C to stop)")
        while True:
            c, a = srv.accept(); handle_client(c, a)
    except KeyboardInterrupt: log.info("\nServer stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
