# Application Layer Protocols – Theory

## 1. OSI Model Overview

The **Open Systems Interconnection (OSI)** model is a 7-layer reference framework standardised by ISO that describes how data moves from one application to another across a network.

| Layer | Name           | Function                          | Example Protocols       |
|:-----:|----------------|-----------------------------------|-------------------------|
| 7     | Application    | End-user services & interfaces    | HTTP, FTP, SMTP, SSH    |
| 6     | Presentation   | Data translation, encryption      | SSL/TLS, JPEG, ASCII    |
| 5     | Session        | Session management                | NetBIOS, RPC            |
| 4     | Transport      | Reliable / unreliable delivery    | TCP, UDP                |
| 3     | Network        | Logical addressing & routing      | IP, ICMP, ARP           |
| 2     | Data Link      | Framing & MAC addressing          | Ethernet, Wi-Fi         |
| 1     | Physical       | Bit transmission on the medium    | Cables, Radio signals   |

---

## 2. Application Layer (Layer 7)

The **Application Layer** is the topmost layer and is closest to the end user.  It provides network services directly to user applications such as web browsers, email clients, and file-transfer programs.

Key responsibilities:
- Identifying communication partners
- Determining resource availability
- Synchronising communication

All protocols implemented in this project operate at this layer (with some spanning the Presentation layer for encryption).

---

## 3. HTTP vs HTTPS

### HTTP (HyperText Transfer Protocol)
- **Port:** 80 (this project uses 8080)
- **RFC:** 2616 (HTTP/1.1)
- Communication is in **plain text**.
- Client sends a request (e.g. `GET / HTTP/1.1`), server replies with a status code and body.
- **Stateless** – each request is independent.

### HTTPS (HTTP Secure)
- **Port:** 443 (this project uses 4443)
- Wraps HTTP inside a **TLS/SSL** tunnel.
- Provides **encryption**, **integrity**, and **authentication**.
- The server presents a digital certificate; the client verifies it before establishing a symmetric key.
- Uses `ssl.SSLContext` in Python.

| Feature        | HTTP          | HTTPS                |
|----------------|---------------|----------------------|
| Encryption     | None          | TLS / SSL            |
| Port           | 80            | 443                  |
| Speed          | Faster        | Slight overhead      |
| Certificate    | Not required  | Required             |
| Use case       | Local / dev   | Production / secure  |

---

## 4. FTP (File Transfer Protocol)

- **Port:** 21 (this project uses 2121)
- **RFC:** 959
- Uses **two channels**: a *control channel* (port 21) for commands, and a *data channel* for file transfers.
- Common commands: `USER`, `PASS`, `LIST`, `RETR` (download), `STOR` (upload), `QUIT`.
- Authentication via username/password (plain text unless wrapped in TLS).
- Modes: **Active** (server connects back to client) and **Passive** (client initiates data connection).

### FTP Workflow
```
Client                          Server
  |--- USER admin ------------->|
  |<-- 331 Need password -------|
  |--- PASS admin123 ---------->|
  |<-- 230 Login OK ------------|
  |--- LIST ------------------->|
  |<-- 150 Listing ... ---------|
  |<-- (file list data) --------|
  |<-- 226 Complete ------------|
  |--- QUIT ------------------->|
  |<-- 221 Goodbye -------------|
```

---

## 5. SMTP (Simple Mail Transfer Protocol)

- **Port:** 25 (this project uses 2525)
- **RFC:** 5321
- Text-based protocol used to **send** email between servers (or from client to server).
- Conversation flow:

```
Client                          Server
  |<-- 220 Ready ---------------|
  |--- HELO client ------------>|
  |<-- 250 Hello ----------------|
  |--- MAIL FROM:<a@b.com> ---->|
  |<-- 250 OK ------------------|
  |--- RCPT TO:<c@d.com> ------>|
  |<-- 250 OK ------------------|
  |--- DATA ------------------->|
  |<-- 354 Start input ---------|
  |--- (message body) --------->|
  |--- . ---------------------->|  ← single dot terminates
  |<-- 250 OK: delivered -------|
  |--- QUIT ------------------->|
  |<-- 221 Bye -----------------|
```

- **SMTP is for sending only**; receiving/reading email uses POP3 or IMAP.

---

## 6. DHCP (Dynamic Host Configuration Protocol)

- **Port:** 67 (server), 68 (client) – this project uses UDP 6700 for simulation
- **RFC:** 2131
- Automatically assigns IP addresses to hosts on a network.

### DORA Process

| Step       | Direction       | Description                                 |
|------------|-----------------|---------------------------------------------|
| **D**iscover | Client → Broadcast | "I need an IP address"                    |
| **O**ffer    | Server → Client    | "Here is an available IP"                 |
| **R**equest  | Client → Server    | "I accept this IP"                        |
| **A**ck      | Server → Client    | "Confirmed, the IP is yours (lease time)" |

The server maintains an **IP pool** and a **lease table** mapping MAC addresses to assigned IPs.

---

## 7. SSH & SFTP

### SSH (Secure Shell)
- **Port:** 22
- **RFC:** 4253
- Provides a **secure, encrypted** channel between two networked hosts.
- Used for remote command execution, tunnelling, and port forwarding.
- Authentication methods: password, public key, keyboard-interactive.
- In Python, the **paramiko** library provides a full SSH2 implementation.

### SFTP (SSH File Transfer Protocol)
- **Port:** 22 (runs over SSH)
- **RFC:** Draft (Internet Draft, not a formal RFC)
- Provides **secure file transfer** over an SSH connection.
- Unlike FTP, SFTP uses a **single encrypted channel** for both commands and data.
- Supports: upload, download, directory listing, rename, delete.

| Feature     | FTP                     | SFTP                      |
|-------------|-------------------------|---------------------------|
| Encryption  | None (or FTPS)          | Always encrypted (SSH)    |
| Ports       | 21 + data port          | 22 only                   |
| Firewall    | Problematic (2 ports)   | Friendly (1 port)         |
| Speed       | Faster (no encryption)  | Slightly slower            |

---

## 8. Real-World Usage

| Protocol | Real-World Application                                    |
|----------|-----------------------------------------------------------|
| HTTP     | Web browsing, REST APIs, microservice communication       |
| HTTPS    | Online banking, e-commerce, any site requiring security   |
| FTP      | Bulk file transfers, website deployment, backups          |
| SMTP     | Email delivery (Gmail, Outlook, corporate mail servers)   |
| DHCP     | Automatic IP assignment in home/office/enterprise LANs    |
| SSH      | Remote server administration, CI/CD pipelines, tunnelling |
| SFTP     | Secure file exchange, automated backup scripts            |

---

## 9. Port Numbers Table

| Protocol | Standard Port | Project Port | Transport |
|----------|:------------:|:------------:|:---------:|
| HTTP     | 80           | 8080         | TCP       |
| HTTPS    | 443          | 4443         | TCP       |
| FTP      | 21           | 2121         | TCP       |
| SMTP     | 25           | 2525         | TCP       |
| DHCP     | 67/68        | 6700         | UDP       |
| SSH      | 22           | 22           | TCP       |
| SFTP     | 22           | 22           | TCP       |

---

*This document accompanies the `application_layer_protocols` Python project.*
