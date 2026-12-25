#!/usr/bin/env python3
import os, sys, socket, base64, urllib.parse, threading
host, port = sys.argv[1], int(sys.argv[2])
u = urllib.parse.urlparse(os.environ["https_proxy"])
s = socket.create_connection((u.hostname, u.port))
auth = ""
if u.username:
    cred = base64.b64encode(f"{urllib.parse.unquote(u.username)}:{urllib.parse.unquote(u.password or '')}".encode()).decode()
    auth = f"Proxy-Authorization: Basic {cred}\r\n"
s.sendall(f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n{auth}\r\n".encode())
buf = b""
while b"\r\n\r\n" not in buf:
    chunk = s.recv(4096)
    if not chunk: sys.exit(1)
    buf += chunk
if b" 200 " not in buf.split(b"\r\n")[0]:
    sys.stderr.write(buf.decode(errors="replace")[:500]); sys.exit(1)
def pump(src, dst):
    try:
        while True:
            d = src.recv(65536) if hasattr(src,"recv") else os.read(src,65536)
            if not d: break
            if hasattr(dst,"sendall"): dst.sendall(d)
            else: os.write(dst,d)
    except Exception: pass
    try: s.shutdown(socket.SHUT_RDWR)
    except Exception: pass
threading.Thread(target=pump,args=(0,s),daemon=True).start()
pump(s,1)
