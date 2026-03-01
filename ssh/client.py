"""SSH Client – Connects via paramiko, authenticates, and executes remote commands interactively."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger
log = get_logger("SSH-Client")

try: import paramiko
except ImportError: log.error("paramiko not installed. Run: pip install paramiko"); sys.exit(1)

# Default to demo server port (2222). Change to 22 for real SSH servers.
HOST, PORT = "127.0.0.1", 2222

def run_client():
    print("=" * 50 + "\n  SSH Client (paramiko)\n" + "=" * 50)
    host = input(f"Hostname/IP [{HOST}]: ").strip() or HOST
    port = int(input(f"Port [{PORT}]: ").strip() or str(PORT))
    user = input("Username: ").strip()
    pwd  = input("Password: ").strip()

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        log.info(f"Connecting to {host}:{port} as '{user}' ...")
        client.connect(hostname=host, port=port, username=user, password=pwd, timeout=10)
        log.info("Connected.\n")
        print(f"Type commands. 'exit' to quit.\n")
        while True:
            cmd = input(f"{user}@{host}$ ").strip()
            if not cmd: continue
            if cmd.lower() in ("exit","quit"): break
            _, stdout, stderr = client.exec_command(cmd)
            out, err = stdout.read().decode(errors="replace"), stderr.read().decode(errors="replace")
            if out: print(out, end="")
            if err: print(f"[STDERR] {err}", end="")
            print()
    except paramiko.AuthenticationException: log.error("Authentication failed.")
    except paramiko.SSHException as e: log.error(f"SSH error: {e}")
    except Exception as e: log.error(f"Error: {e}")
    finally: client.close(); log.info("SSH connection closed.")

if __name__ == "__main__": run_client()
