"""FTP Client – Interactive client for LIST, STOR, RETR, QUIT."""
import socket, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("FTP-Client")
HOST, PORT = "127.0.0.1", 2121

def recv(sock): return sock.recv(4096).decode("utf-8", errors="replace").strip()

def run_client():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        log.info(f"Connecting to {HOST}:{PORT} ..."); sock.connect((HOST, PORT))
        print(f"Server: {recv(sock)}")
        # Authenticate
        sock.sendall(f"USER {input('Username: ').strip()}\r\n".encode()); print(f"Server: {recv(sock)}")
        sock.sendall(f"PASS {input('Password: ').strip()}\r\n".encode())
        r = recv(sock); print(f"Server: {r}")
        if not r.startswith("230"): log.error("Auth failed."); return

        print("\nCommands: LIST | STOR <file> | RETR <file> | QUIT\n")
        while True:
            raw = input("ftp> ").strip()
            if not raw: continue
            parts = raw.split(" ", 1)
            cmd, arg = parts[0].upper(), (parts[1] if len(parts) > 1 else "")

            if cmd == "LIST":
                sock.sendall(b"LIST\r\n")
                print(f"Server: {recv(sock)}")  # 150
                print(f"Files:\n{recv(sock)}")   # listing
                print(f"Server: {recv(sock)}")  # 226
            elif cmd == "STOR":
                if not arg or not os.path.isfile(arg): print("File not found." if arg else "Usage: STOR <path>"); continue
                fn, sz = os.path.basename(arg), os.path.getsize(arg)
                sock.sendall(f"STOR {fn}\r\n".encode()); print(f"Server: {recv(sock)}")
                sock.sendall(f"{sz}\r\n".encode())
                with open(arg, "rb") as f:
                    while (chunk := f.read(4096)): sock.sendall(chunk)
                print(f"Server: {recv(sock)}"); log.info(f"Uploaded '{fn}' ({sz}B)")
            elif cmd == "RETR":
                if not arg: print("Usage: RETR <filename>"); continue
                sock.sendall(f"RETR {arg}\r\n".encode())
                r = recv(sock); print(f"Server: {r}")
                if r.startswith("550"): continue
                try: sz = int(recv(sock).strip())
                except ValueError: log.error("Bad size"); continue
                rcvd = 0
                with open(arg, "wb") as f:
                    while rcvd < sz:
                        chunk = sock.recv(min(4096, sz - rcvd))
                        if not chunk: break
                        f.write(chunk); rcvd += len(chunk)
                print(f"Server: {recv(sock)}"); log.info(f"Downloaded '{arg}' ({rcvd}B)")
            elif cmd == "QUIT":
                sock.sendall(b"QUIT\r\n"); print(f"Server: {recv(sock)}"); break
            else: print(f"Unknown: {cmd}")
    except ConnectionRefusedError: log.error(f"Connection refused. Is FTP server running on {HOST}:{PORT}?")
    except Exception as e: log.error(f"Client error: {e}")
    finally: sock.close()

if __name__ == "__main__": run_client()
