"""HTTP Client – Raw socket client. Sends GET / and prints the response."""
import socket, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("HTTP-Client")
HOST, PORT = "127.0.0.1", 8080

def send_get_request(host=HOST, port=PORT, path="/"):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        log.info(f"Connecting to {host}:{port} ...")
        sock.connect((host, port))
        request = f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nConnection: close\r\n\r\n"
        sock.sendall(request.encode())
        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk: break
            response += chunk
        log.info("Response received:")
        print("=" * 60 + "\n" + response.decode("utf-8", errors="replace") + "\n" + "=" * 60)
    except ConnectionRefusedError:
        log.error(f"Connection refused. Is the HTTP server running on {host}:{port}?")
    except Exception as e: log.error(f"Client error: {e}")
    finally: sock.close()

if __name__ == "__main__": send_get_request()
