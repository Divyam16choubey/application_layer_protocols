"""main.py – Application Layer Protocols: Menu-driven protocol selector."""
import subprocess, sys, os

BASE = os.path.dirname(os.path.abspath(__file__))

PROTOCOLS = {
    "1": ("HTTP",              os.path.join(BASE,"http","server.py"),   os.path.join(BASE,"http","client.py")),
    "2": ("HTTPS",             os.path.join(BASE,"https_","server.py"), os.path.join(BASE,"https_","client.py")),
    "3": ("FTP",               os.path.join(BASE,"ftp","server.py"),    os.path.join(BASE,"ftp","client.py")),
    "4": ("SMTP",              os.path.join(BASE,"smtp","server.py"),   os.path.join(BASE,"smtp","client.py")),
    "5": ("DHCP (Simplified)", os.path.join(BASE,"dhcp","server.py"),   os.path.join(BASE,"dhcp","client.py")),
    "6": ("SSH",               os.path.join(BASE,"ssh","server.py"),    os.path.join(BASE,"ssh","client.py")),
    "7": ("SFTP",              os.path.join(BASE,"sftp","server.py"),   os.path.join(BASE,"sftp","client.py")),
}

def run_module(path):
    print(f"\n  Launching: {path}\n" + "-"*60)
    try: subprocess.run([sys.executable, path])
    except KeyboardInterrupt: print("\n  Stopped by user.")
    except Exception as e: print(f"\n  Error: {e}")
    print("-"*60)

def main():
    print(f"\n{'='*60}\n   APPLICATION LAYER PROTOCOLS – Python Implementation\n{'='*60}\n")
    while True:
        print("  Select Protocol:\n  " + "-"*40)
        for k,(name,_,_) in PROTOCOLS.items(): print(f"    {k}. {name}")
        print("    0. Exit\n")
        ch = input("  Choice (0-7): ").strip()
        if ch == "0": print("\n  Goodbye!\n"); break
        if ch not in PROTOCOLS: print("\n  [!] Invalid.\n"); continue
        name, srv, cli = PROTOCOLS[ch]
        print(f"\n  {name} – Run as:\n  " + "-"*30)
        print("    1. Server\n    2. Client\n    0. Back\n")
        role = input("  Role (0/1/2): ").strip()
        if role == "0": continue
        elif role == "1": run_module(srv)
        elif role == "2": run_module(cli)
        else: print("\n  [!] Invalid role.\n")

if __name__ == "__main__": main()
