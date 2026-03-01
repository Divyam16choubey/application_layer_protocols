"""DHCP Client – Performs full DORA handshake (Discover→Offer→Request→Ack) over UDP."""
import socket, json, uuid, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.logger import get_logger

log = get_logger("DHCP-Client")
HOST, PORT = "127.0.0.1", 6700

def get_mac():
    m = uuid.getnode()
    return ":".join(f"{(m >> (8*i)) & 0xFF:02x}" for i in reversed(range(6)))

def run_client():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); sock.settimeout(5)
    mac = get_mac(); log.info(f"MAC: {mac}")
    try:
        # DISCOVER
        sock.sendto(json.dumps({"type":"DISCOVER","mac":mac}).encode(), (HOST, PORT))
        log.info("[DISCOVER] Sent → looking for DHCP server ...")
        # OFFER
        offer = json.loads(sock.recvfrom(4096)[0].decode())
        if offer.get("type") != "OFFER": log.error(f"Expected OFFER: {offer}"); return
        ip = offer["offered_ip"]
        log.info(f"[OFFER] ← IP={ip}, Mask={offer['subnet_mask']}, GW={offer['gateway']}, Lease={offer['lease_time']}s")
        # REQUEST
        sock.sendto(json.dumps({"type":"REQUEST","mac":mac,"requested_ip":ip}).encode(), (HOST, PORT))
        log.info(f"[REQUEST] → requesting {ip}")
        # ACK
        ack = json.loads(sock.recvfrom(4096)[0].decode())
        if ack.get("type") == "ACK":
            log.info(f"[ACK] ← {ack['assigned_ip']} assigned!")
            print(f"\n{'='*50}\n  Assigned IP : {ack['assigned_ip']}\n  Subnet Mask : {ack['subnet_mask']}\n  Gateway     : {ack['gateway']}\n  Lease Time  : {ack['lease_time']}s\n{'='*50}\n")
        else: log.warning(f"Lease rejected: {ack}")
    except socket.timeout: log.error("No response (timed out).")
    except ConnectionRefusedError: log.error("Connection refused. Is DHCP server running?")
    except Exception as e: log.error(f"Client error: {e}")
    finally: sock.close()

if __name__ == "__main__": run_client()
