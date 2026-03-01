# Application Layer Protocols – Python Implementation

A hands-on Python 3 project implementing **7 Application Layer protocols** using socket programming, the `ssl` module, and `paramiko`.

## Protocols Implemented

| # | Protocol | Server | Client | Transport |
|---|----------|:------:|:------:|:---------:|
| 1 | HTTP     | ✅     | ✅     | TCP/8080  |
| 2 | HTTPS    | ✅     | ✅     | TCP/4443  |
| 3 | FTP      | ✅     | ✅     | TCP/2121  |
| 4 | SMTP     | ✅     | ✅     | TCP/2525  |
| 5 | DHCP     | ✅     | ✅     | UDP/6700  |
| 6 | SSH      | —      | ✅     | TCP/22    |
| 7 | SFTP     | —      | ✅     | TCP/22    |

> SSH and SFTP clients connect to a **real SSH server** (e.g. OpenSSH). No custom server is needed; `paramiko` handles the client side.

---

## Project Structure

```
application_layer_protocols/
├── main.py              ← Protocol selector (entry point)
├── theory.md            ← Academic explanation of all protocols
├── README.md            ← This file
│
├── http/
│   ├── server.py        ← Raw-socket HTTP server (port 8080)
│   └── client.py        ← HTTP client
│
├── https_/
│   ├── server.py        ← TLS-wrapped HTTP server (port 4443)
│   ├── client.py        ← HTTPS client
│   ├── cert.pem         ← (generated) Self-signed certificate
│   └── key.pem          ← (generated) Private key
│
├── ftp/
│   ├── server.py        ← Socket-based FTP server (port 2121)
│   ├── client.py        ← Interactive FTP client
│   └── ftp_root/        ← File storage directory
│
├── smtp/
│   ├── server.py        ← Socket-based SMTP server (port 2525)
│   ├── client.py        ← SMTP client
│   └── mailbox/         ← Saved emails
│
├── dhcp/
│   ├── server.py        ← Simulated DHCP server (UDP 6700)
│   └── client.py        ← DHCP client (DORA flow)
│
├── ssh/
│   └── client.py        ← SSH client (paramiko)
│
├── sftp/
│   └── client.py        ← SFTP client (paramiko)
│
└── utils/
    └── logger.py        ← Shared coloured logging utility
```

---

## Prerequisites

- **Python 3.7+**
- **paramiko** (for SSH/SFTP)
- **OpenSSL** (for HTTPS certificate generation)

### Install dependencies

```bash
pip install paramiko
```

---

## Quick Start

### Run the menu

```bash
cd application_layer_protocols
python main.py
```

Select a protocol number → choose **Server** or **Client** → the module launches.

### Run modules directly

```bash
# Terminal 1 – start a server
python http/server.py

# Terminal 2 – run the client
python http/client.py
```

---

## HTTPS Certificate Generation

Before running the HTTPS server, generate a self-signed certificate.

### Using OpenSSL (recommended)

```bash
cd https_
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
```

### Using Python (alternative)

If OpenSSL CLI is not available, you can use Python's `ssl` module through a helper script, or install a pre-built certificate. The files needed are:
- `https_/cert.pem` – The certificate
- `https_/key.pem`  – The private key

---

## Protocol Usage Examples

### HTTP
```
Terminal 1:  python http/server.py      → Listening on http://127.0.0.1:8080
Terminal 2:  python http/client.py      → Sends GET /, prints HTML response
```

### FTP
```
Terminal 1:  python ftp/server.py       → Listening on 127.0.0.1:2121
Terminal 2:  python ftp/client.py       → Login, then: LIST / STOR file / RETR file / QUIT
```

### SMTP
```
Terminal 1:  python smtp/server.py      → Listening on 127.0.0.1:2525
Terminal 2:  python smtp/client.py      → Compose and send an email
             Check smtp/mailbox/ for saved mail files.
```

### DHCP
```
Terminal 1:  python dhcp/server.py      → Listening on 127.0.0.1:6700 (UDP)
Terminal 2:  python dhcp/client.py      → Performs DORA handshake, receives IP
```

### SSH
```
python ssh/client.py                    → Prompts for host, user, password
                                          Executes commands on remote server
```

### SFTP
```
python sftp/client.py                   → Prompts for host, user, password
                                          Commands: ls, put, get, exit
```

---

## Theory

See [`theory.md`](theory.md) for a concise academic explanation of:
- OSI Model
- Application Layer
- HTTP vs HTTPS
- FTP, SMTP, DHCP, SSH, SFTP
- Real-world usage and port numbers

---

## License

This project is for educational purposes.
