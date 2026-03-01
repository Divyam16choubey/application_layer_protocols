"""SSH Demo Server – Paramiko-based SSH server on localhost for demonstration.
Accepts password auth, executes commands locally, and returns output.
Run this in Terminal 1, then run ssh/client.py in Terminal 2.
"""
import socket, threading, subprocess, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger
log = get_logger("SSH-Server")

try: import paramiko
except ImportError: log.error("paramiko not installed. Run: pip install paramiko"); sys.exit(1)

HOST, PORT = "127.0.0.1", 2222
DEMO_USER, DEMO_PASS = "admin", "admin123"

# Generate or load a host key for the server
HOST_KEY = paramiko.RSAKey.generate(2048)


class DemoSSHServer(paramiko.ServerInterface):
    """Minimal SSH server interface for demo purposes."""
    def __init__(self):
        self.event = threading.Event()

    def check_channel_request(self, kind, chanid):
        if kind == "session": return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_auth_password(self, username, password):
        if username == DEMO_USER and password == DEMO_PASS:
            log.info(f"Auth OK for '{username}'")
            return paramiko.AUTH_SUCCESSFUL
        log.warning(f"Auth FAILED for '{username}'")
        return paramiko.AUTH_FAILED

    def check_channel_exec_request(self, channel, command):
        self.event.set()
        return True

    def get_allowed_auths(self, username):
        return "password"

    def check_channel_shell_request(self, channel):
        self.event.set()
        return True


def handle_client(client_sock, addr):
    """Handle one SSH client session."""
    transport = paramiko.Transport(client_sock)
    transport.add_server_key(HOST_KEY)
    server = DemoSSHServer()

    try:
        transport.start_server(server=server)
    except paramiko.SSHException:
        log.error(f"SSH negotiation failed with {addr}")
        return

    # Wait for client to open a channel
    chan = transport.accept(timeout=30)
    if chan is None:
        log.error(f"No channel from {addr}")
        transport.close()
        return

    log.info(f"Session opened for {addr}")
    chan.send(f"Welcome to SSH Demo Server!\r\nUser: {DEMO_USER} | Type 'exit' to quit.\r\n\r\n$ ".encode())

    # Interactive command loop
    buf = ""
    try:
        while True:
            data = chan.recv(1024)
            if not data: break
            text = data.decode("utf-8", errors="replace")

            for ch in text:
                if ch in ("\r", "\n"):
                    cmd = buf.strip()
                    buf = ""
                    if not cmd:
                        chan.send(b"\r\n$ ")
                        continue
                    if cmd.lower() in ("exit", "quit"):
                        chan.send(b"\r\nGoodbye!\r\n")
                        log.info(f"[{addr}] Session closed by user.")
                        chan.close()
                        transport.close()
                        return

                    log.info(f"[{addr}] Exec: {cmd}")
                    try:
                        result = subprocess.run(
                            cmd, shell=True, capture_output=True,
                            text=True, timeout=10
                        )
                        output = result.stdout + result.stderr
                        if not output: output = "(no output)\n"
                    except subprocess.TimeoutExpired:
                        output = "(command timed out)\n"
                    except Exception as e:
                        output = f"(error: {e})\n"

                    # Send output with proper line endings
                    for line in output.splitlines():
                        chan.send((line + "\r\n").encode())
                    chan.send(b"$ ")
                else:
                    buf += ch
                    chan.send(ch.encode())  # echo back

    except Exception as e:
        log.error(f"Session error {addr}: {e}")
    finally:
        chan.close()
        transport.close()
        log.info(f"Connection closed: {addr}")


def start_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"SSH Demo Server on {HOST}:{PORT}")
        log.info(f"Credentials: {DEMO_USER} / {DEMO_PASS}")
        log.info("Press Ctrl+C to stop.\n")
        while True:
            c, a = srv.accept()
            log.info(f"Connection from {a}")
            threading.Thread(target=handle_client, args=(c, a), daemon=True).start()
    except KeyboardInterrupt: log.info("\nSSH Server stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
