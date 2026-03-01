"""SFTP Client – File upload/download via paramiko SFTP over SSH."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger
log = get_logger("SFTP-Client")

try: import paramiko
except ImportError: log.error("paramiko not installed. Run: pip install paramiko"); sys.exit(1)

# Default to demo server port (2222). Change to 22 for real SSH servers.
HOST, PORT = "127.0.0.1", 2222

def run_client():
    print("=" * 50 + "\n  SFTP Client (paramiko)\n" + "=" * 50)
    host = input(f"Hostname/IP [{HOST}]: ").strip() or HOST
    port = int(input(f"Port [{PORT}]: ").strip() or str(PORT))
    user = input("Username: ").strip()
    pwd  = input("Password: ").strip()

    transport = sftp = None
    try:
        log.info(f"Connecting to {host}:{port} ...")
        transport = paramiko.Transport((host, port))
        transport.connect(username=user, password=pwd)
        sftp = paramiko.SFTPClient.from_transport(transport)
        log.info("SFTP session opened.\n")
        print("Commands: ls [dir] | put <local> <remote> | get <remote> <local> | exit\n")
        while True:
            raw = input("sftp> ").strip()
            if not raw: continue
            parts = raw.split(); cmd = parts[0].lower()
            if cmd == "ls":
                try:
                    for entry in sftp.listdir_attr(parts[1] if len(parts)>1 else "."): print(str(entry))
                    print()
                except Exception as e: log.error(f"ls: {e}")
            elif cmd == "put":
                if len(parts)<3: print("Usage: put <local> <remote>"); continue
                if not os.path.isfile(parts[1]): log.error(f"Not found: {parts[1]}"); continue
                try: sftp.put(parts[1], parts[2]); log.info(f"Uploaded {parts[1]} → {parts[2]}")
                except Exception as e: log.error(f"Upload: {e}")
            elif cmd == "get":
                if len(parts)<3: print("Usage: get <remote> <local>"); continue
                try: sftp.get(parts[1], parts[2]); log.info(f"Downloaded {parts[1]} → {parts[2]}")
                except Exception as e: log.error(f"Download: {e}")
            elif cmd in ("exit","quit"): break
            else: print(f"Unknown: {cmd}")
    except paramiko.AuthenticationException: log.error("Authentication failed.")
    except Exception as e: log.error(f"Error: {e}")
    finally:
        if sftp: sftp.close()
        if transport: transport.close()
        log.info("SFTP session closed.")

if __name__ == "__main__": run_client()
