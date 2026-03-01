"""SFTP Demo Server – Paramiko-based SFTP server on localhost for demonstration.
Serves files from sftp/sftp_root/. Run this in Terminal 1, then sftp/client.py in Terminal 2.
"""
import socket, threading, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger
log = get_logger("SFTP-Server")

try: import paramiko
except ImportError: log.error("paramiko not installed. Run: pip install paramiko"); sys.exit(1)

HOST, PORT = "127.0.0.1", 2222
DEMO_USER, DEMO_PASS = "admin", "admin123"
SFTP_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sftp_root")
os.makedirs(SFTP_ROOT, exist_ok=True)

HOST_KEY = paramiko.RSAKey.generate(2048)


class StubSFTPHandle(paramiko.SFTPHandle):
    """Handle for open files."""
    def stat(self):
        try: return paramiko.SFTPAttributes.from_stat(os.fstat(self.readfile.fileno()))
        except: return paramiko.SFTP_OP_UNSUPPORTED


class StubSFTPServer(paramiko.SFTPServerInterface):
    """SFTP server that maps all paths to SFTP_ROOT."""
    ROOT = SFTP_ROOT

    def _realpath(self, path):
        # Map virtual path to real path under SFTP_ROOT
        path = path.replace("\\", "/")
        if path.startswith("/"): path = path[1:]
        return os.path.join(self.ROOT, path)

    def list_folder(self, path):
        rp = self._realpath(path)
        try:
            out = []
            for f in os.listdir(rp):
                attr = paramiko.SFTPAttributes.from_stat(os.stat(os.path.join(rp, f)))
                attr.filename = f
                out.append(attr)
            return out
        except OSError as e:
            return paramiko.SFTP_NO_SUCH_FILE

    def stat(self, path):
        rp = self._realpath(path)
        try: return paramiko.SFTPAttributes.from_stat(os.stat(rp))
        except OSError: return paramiko.SFTP_NO_SUCH_FILE

    lstat = stat

    def open(self, path, flags, attr):
        rp = self._realpath(path)
        try:
            # Determine file mode from flags
            if flags & os.O_WRONLY:
                mode = "wb" if flags & os.O_APPEND == 0 else "ab"
            elif flags & os.O_RDWR:
                mode = "r+b"
            else:
                mode = "rb"
            # Create file if needed
            if flags & os.O_CREAT:
                mode = "wb"
            f = open(rp, mode)
            handle = StubSFTPHandle(flags)
            handle.filename = rp
            handle.readfile = f
            handle.writefile = f
            log.info(f"Opened: {rp}")
            return handle
        except OSError as e:
            return paramiko.SFTP_NO_SUCH_FILE

    def remove(self, path):
        rp = self._realpath(path)
        try: os.remove(rp); return paramiko.SFTP_OK
        except OSError: return paramiko.SFTP_NO_SUCH_FILE

    def rename(self, oldpath, newpath):
        try: os.rename(self._realpath(oldpath), self._realpath(newpath)); return paramiko.SFTP_OK
        except OSError: return paramiko.SFTP_NO_SUCH_FILE

    def mkdir(self, path, attr):
        try: os.mkdir(self._realpath(path)); return paramiko.SFTP_OK
        except OSError: return paramiko.SFTP_NO_SUCH_FILE

    def rmdir(self, path):
        try: os.rmdir(self._realpath(path)); return paramiko.SFTP_OK
        except OSError: return paramiko.SFTP_NO_SUCH_FILE


class DemoServer(paramiko.ServerInterface):
    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED

    def check_auth_password(self, username, password):
        if username == DEMO_USER and password == DEMO_PASS:
            log.info(f"Auth OK: '{username}'")
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED

    def get_allowed_auths(self, username):
        return "password"


def handle_client(client_sock, addr):
    transport = paramiko.Transport(client_sock)
    transport.add_server_key(HOST_KEY)
    transport.set_subsystem_handler("sftp", paramiko.SFTPServer, StubSFTPServer)
    try:
        transport.start_server(server=DemoServer())
        log.info(f"SFTP session from {addr}")
        # Keep alive until client disconnects
        while transport.is_active():
            transport.join(timeout=1)
    except Exception as e:
        log.error(f"Error {addr}: {e}")
    finally:
        transport.close()
        log.info(f"Closed: {addr}")


def start_server():
    # Create a sample file for demo
    sample = os.path.join(SFTP_ROOT, "sample.txt")
    if not os.path.exists(sample):
        with open(sample, "w") as f:
            f.write("This is a sample file on the SFTP server.\nUse 'get sample.txt local.txt' to download it.\n")

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT)); srv.listen(5)
        log.info(f"SFTP Demo Server on {HOST}:{PORT}")
        log.info(f"SFTP root: {SFTP_ROOT}")
        log.info(f"Credentials: {DEMO_USER} / {DEMO_PASS}")
        log.info("Press Ctrl+C to stop.\n")
        while True:
            c, a = srv.accept()
            threading.Thread(target=handle_client, args=(c, a), daemon=True).start()
    except KeyboardInterrupt: log.info("\nSFTP Server stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: srv.close()

if __name__ == "__main__": start_server()
