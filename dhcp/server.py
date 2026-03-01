"""DHCP Server – Simulated DORA flow over UDP port 6700. Manages IP pool 192.168.1.100–200."""
import socket, json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("DHCP-Server")
HOST, PORT = "127.0.0.1", 6700
SUBNET, MASK, GW, LEASE = "192.168.1", "255.255.255.0", "192.168.1.1", 3600
available = [f"{SUBNET}.{i}" for i in range(100, 201)]
leases, offers = {}, {}  # mac→ip

def handle_discover(data, addr, sock):
    mac = data.get("mac", "unknown"); log.info(f"[DISCOVER] MAC={mac}")
    ip = leases.get(mac, available[0] if available else None)
    if not ip: log.warning("No IPs available!"); return
    offers[mac] = ip
    sock.sendto(json.dumps({"type":"OFFER","offered_ip":ip,"subnet_mask":MASK,"gateway":GW,"lease_time":LEASE}).encode(), addr)
    log.info(f"[OFFER] → {ip} to MAC={mac}")

def handle_request(data, addr, sock):
    mac, req_ip = data.get("mac","unknown"), data.get("requested_ip","")
    log.info(f"[REQUEST] MAC={mac} IP={req_ip}")
    if mac in offers and offers[mac] == req_ip:
        if req_ip in available: available.remove(req_ip)
        leases[mac] = req_ip; del offers[mac]
        sock.sendto(json.dumps({"type":"ACK","assigned_ip":req_ip,"subnet_mask":MASK,"gateway":GW,"lease_time":LEASE}).encode(), addr)
        log.info(f"[ACK] {req_ip} → MAC={mac} | Leases: {leases}")
    else:
        sock.sendto(json.dumps({"type":"NACK","message":"No matching offer."}).encode(), addr)
        log.warning(f"[NACK] MAC={mac}")

def start_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((HOST, PORT))
        log.info(f"DHCP Server on {HOST}:{PORT} (UDP) | Pool: {SUBNET}.100–200  (Ctrl+C to stop)")
        while True:
            raw, addr = sock.recvfrom(4096)
            try: data = json.loads(raw.decode())
            except json.JSONDecodeError: log.warning(f"Invalid JSON from {addr}"); continue
            t = data.get("type","").upper()
            if t == "DISCOVER": handle_discover(data, addr, sock)
            elif t == "REQUEST": handle_request(data, addr, sock)
            else: log.warning(f"Unknown type: {t}")
    except KeyboardInterrupt: log.info("\nDHCP Server stopped.")
    except Exception as e: log.error(f"Server error: {e}")
    finally: sock.close()

if __name__ == "__main__": start_server()
