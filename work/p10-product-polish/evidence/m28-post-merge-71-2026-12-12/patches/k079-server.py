#!/usr/bin/env python3
"""K-079 实验用的本地 git 服务器（smart HTTP：把请求转给 git http-backend）。只监听 127.0.0.1。
用法：k079-server.py <http|https> <端口> <仓库根目录> [cert.pem key.pem]
环境变量：K079_AUTH=<用户名:口令>——设了就要求对得上（Authorization: Basic …，或者查询串里 token=<口令>），不然回 401。
路径以 /redir.git 开头的一律 301 到 /repo.git?token=<口令>（故意把令牌带回地址里，看 git 打不打「redirecting to」）。"""
import base64, os, re, ssl, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
mode, port, root = sys.argv[1], int(sys.argv[2]), sys.argv[3]
AUTH = os.environ.get("K079_AUTH", "")
KEEP = ("content-type", "cache-control", "expires", "pragma", "www-authenticate", "content-encoding", "location", "content-disposition")
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, fmt, *a):
        sys.stderr.write("%s %s\n" % (self.command, self.path))
    def reply(self, status, body=b"", headers=()):
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)
    def read_body(self):
        if (self.headers.get("Transfer-Encoding") or "").lower() == "chunked":
            out = b""
            while True:
                n = int(self.rfile.readline().split(b";")[0].strip() or b"0", 16)
                if n == 0:
                    self.rfile.readline()
                    return out
                out += self.rfile.read(n)
                self.rfile.readline()
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))
    def handle_one(self):
        # git 在整个地址后面接 /info/refs?service=…：地址自己带的查询串（?token=…）在前面那一段
        # 地址里已经有问号时，git 接的是「/info/refs&service=…」（第 38、39 轮实测，日志在下面）
        m = re.match(r"^(.*?)(/info/refs|/git-upload-pack|/git-receive-pack|/HEAD)(?:[?&](.*))?$", self.path)
        if not m:   # 带片段的地址：git 先请求了一次不带 /info/refs 的地址本身（当成要 HEAD 文件）
            m = re.match(r"^(.*?)(/HEAD)(?:[?&](.*))?$", self.path + "/HEAD")
        base, tail, query = m.group(1), m.group(2), m.group(3) or ""
        if self.path == base:   # 那个 /HEAD 是这里补的
            tail = "/HEAD"
        path, _, own = base.partition("?")
        if path.startswith("/redir.git"):
            loc = "http://127.0.0.1:%d%s%s?%s" % (port, path.replace("/redir.git", "/repo.git"), tail, "&".join(x for x in (own, query) if x))
            return self.reply(301, headers=[("Location", loc)])
        if AUTH:
            want = "Basic " + base64.b64encode(AUTH.encode()).decode()
            q = dict(p.split("=", 1) for p in (own + "&" + query).split("&") if "=" in p)
            if self.headers.get("Authorization") != want and q.get("token") != AUTH.partition(":")[2]:
                return self.reply(401, headers=[("WWW-Authenticate", 'Basic realm="k079"')])
        path = path + tail
        env = dict(os.environ, GIT_PROJECT_ROOT=root, GIT_HTTP_EXPORT_ALL="1", PATH_INFO=path, QUERY_STRING=query,
                   REQUEST_METHOD=self.command, CONTENT_TYPE=self.headers.get("Content-Type") or "",
                   CONTENT_LENGTH=self.headers.get("Content-Length") or "", REMOTE_USER="user", REMOTE_ADDR="127.0.0.1")
        p = subprocess.run(["git", "http-backend"], input=self.read_body() if self.command == "POST" else b"", capture_output=True, env=env)
        if b"\r\n\r\n" not in p.stdout:
            return self.reply(500, (p.stderr or "http-backend 没有输出\n").encode())
        head, data = p.stdout.split(b"\r\n\r\n", 1)
        status, headers = 200, []
        for line in head.split(b"\r\n"):
            k, _, v = line.partition(b":")
            k, v = k.strip().lower(), v.strip()
            if k == b"status":
                status = int(v.split()[0])
            elif k.decode() in KEEP:
                headers.append((k.decode(), v.decode()))
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    do_GET = do_POST = do_HEAD = handle_one
srv = ThreadingHTTPServer(("127.0.0.1", port), H)
if mode == "https":
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(sys.argv[4], sys.argv[5])
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
srv.serve_forever()
