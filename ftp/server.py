"""FTP Server – Socket-based on port 2121. Supports USER/PASS, LIST, STOR, RETR, QUIT."""
import socket, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("FTP-Server")
HOST, PORT = "127.0.0.1", 2121
FTP_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ftp_root")
os.makedirs(FTP_ROOT, exist_ok=True)
VALID_USER, VALID_PASS = "admin", "admin123"

def reply(conn, code, msg):
    conn.sendall(f"{code} {msg}\r\n".encode()); log.debug(f"  → {code} {msg}")

def handle_client(conn, addr):
    log.info(f"Client connected: {addr}")
    reply(conn, 220, "Welcome to Python FTP Server.")
    authed, username = False, ""
    try:
        while True:
            data = conn.recv(4096).decode("utf-8", errors="replace").strip()
            if not data: break
            log.info(f"[{addr}] ← {data}")
            parts = data.split(" ", 1)
            cmd, arg = parts[0].upper(), (parts[1] if len(parts) > 1 else "")

            if cmd == "USER":
                username = arg; reply(conn, 331, "Username OK, need password.")
            elif cmd == "PASS":
                if username == VALID_USER and arg == VALID_PASS:
                    authed = True; reply(conn, 230, "Login successful."); log.info(f"[{addr}] Authenticated")
                else: reply(conn, 530, "Login incorrect.")
            elif not authed:
                reply(conn, 530, "Please login first.")
            elif cmd == "LIST":
                files = os.listdir(FTP_ROOT)
                reply(conn, 150, "Directory listing.")
                conn.sendall(("\r\n".join(files or ["(empty)"]) + "\r\n").encode())
                reply(conn, 226, "Listing complete.")
            elif cmd == "STOR":
                if not arg: reply(conn, 501, "Syntax: STOR <filename>"); continue
                reply(conn, 150, f"Ready to receive '{arg}'.")
                try: file_size = int(conn.recv(1024).decode().strip())
                except ValueError: reply(conn, 501, "Invalid file size."); continue
                fp = os.path.join(FTP_ROOT, os.path.basename(arg))
                received = 0
                with open(fp, "wb") as f:
                    while received < file_size:
                        chunk = conn.recv(min(4096, file_size - received))
                        if not chunk: break
                        f.write(chunk); received += len(chunk)
                reply(conn, 226, f"File '{arg}' received ({received} bytes).")
            elif cmd == "RETR":
                if not arg: reply(conn, 501, "Syntax: RETR <filename>"); continue
                fp = os.path.join(FTP_ROOT, os.path.basename(arg))
                if not os.path.isfile(fp): reply(conn, 550, f"'{arg}' not found."); continue
                sz = os.path.getsize(fp)
                reply(conn, 150, f"Sending '{arg}' ({sz} bytes).")
                conn.sendall(f"{sz}\r\n".encode())
                with open(fp, "rb") as f:
                    while (chunk := f.read(4096)): conn.sendall(chunk)
                reply(conn, 226, "Transfer complete.")
            elif cmd == "QUIT":
                reply(conn, 221, "Goodbye."); break
            else: reply(conn, 502, f"'{cmd}' not implemented.")
    except Exception as e: log.error(f"Error {addr}: {e}")
    finally: conn.close(); log.info(f"Client disconnected: {addr}")

def start_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"FTP Server on {HOST}:{PORT} | Root: {FTP_ROOT}  (Ctrl+C to stop)")
        while True: c, a = srv.accept(); handle_client(c, a)
    except KeyboardInterrupt: log.info("\nFTP Server stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
