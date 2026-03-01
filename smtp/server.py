"""SMTP Server – Socket-based on port 2525. Handles HELO, MAIL FROM, RCPT TO, DATA, QUIT. Saves mail to mailbox/."""
import socket, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("SMTP-Server")
HOST, PORT = "127.0.0.1", 2525
MAILBOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mailbox")
os.makedirs(MAILBOX, exist_ok=True)

def reply(conn, msg): conn.sendall((msg + "\r\n").encode()); log.debug(f"  → {msg}")

def handle_client(conn, addr):
    log.info(f"Client connected: {addr}")
    reply(conn, "220 localhost SMTP Server Ready")
    mail_from = rcpt_to = ""
    data_mode = False; body_lines = []
    try:
        while True:
            raw = conn.recv(4096).decode("utf-8", errors="replace")
            if not raw: break
            if data_mode:
                body_lines.append(raw)
                if "\r\n.\r\n" in raw or raw.strip() == ".":
                    data_mode = False
                    body = "".join(body_lines).replace("\r\n.\r\n", "").strip()
                    fp = os.path.join(MAILBOX, f"mail_{time.strftime('%Y%m%d_%H%M%S')}.txt")
                    with open(fp, "w", encoding="utf-8") as f:
                        f.write(f"From: {mail_from}\nTo: {rcpt_to}\nDate: {time.strftime('%Y-%m-%d %H:%M:%S')}\n---\n{body}\n")
                    log.info(f"Mail saved → {fp}")
                    reply(conn, "250 OK: Message accepted"); body_lines = []
                continue
            line = raw.strip(); log.info(f"[{addr}] ← {line}"); u = line.upper()
            if u.startswith("HELO") or u.startswith("EHLO"): reply(conn, "250 localhost Hello")
            elif u.startswith("MAIL FROM:"): mail_from = line.split(":", 1)[1].strip().strip("<>"); reply(conn, "250 OK")
            elif u.startswith("RCPT TO:"): rcpt_to = line.split(":", 1)[1].strip().strip("<>"); reply(conn, "250 OK")
            elif u == "DATA": reply(conn, "354 Start mail input; end with <CRLF>.<CRLF>"); data_mode = True
            elif u == "QUIT": reply(conn, "221 Bye"); break
            elif u == "NOOP": reply(conn, "250 OK")
            elif u == "RSET": mail_from = rcpt_to = ""; body_lines = []; reply(conn, "250 OK")
            else: reply(conn, "502 Command not implemented")
    except Exception as e: log.error(f"Error {addr}: {e}")
    finally: conn.close(); log.info(f"Client disconnected: {addr}")

def start_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"SMTP Server on {HOST}:{PORT} | Mailbox: {MAILBOX}  (Ctrl+C to stop)")
        while True: c, a = srv.accept(); handle_client(c, a)
    except KeyboardInterrupt: log.info("\nSMTP Server stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
