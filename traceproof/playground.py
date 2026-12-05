"""Loopback-only demo UI using the exact Python verifier; no external requests."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
import argparse
import json
from .core import verify, InputError, MAX_BYTES

class Handler(BaseHTTPRequestHandler):
    server_version = "TraceProof"
    def log_message(self, *_):
        pass
    def _valid_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
    def _send(self, status, data, kind="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; connect-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)
    def _json(self,status,body):
        self._send(status,json.dumps(body).encode())
    def do_GET(self):
        if not self._valid_host():
            self._json(403,{"error":"invalid host"}); return
        paths={"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8")}
        if self.path not in paths:
            self._json(404,{"error":"not found"}); return
        name,kind=paths[self.path]
        self._send(200,files("traceproof").joinpath("web",name).read_bytes(),kind)
    def do_POST(self):
        origin=f"http://127.0.0.1:{self.server.server_port}"
        if not self._valid_host() or self.headers.get("Origin",origin)!=origin:
            self._json(403,{"error":"invalid origin"}); return
        if self.path!="/api/verify":
            self._json(404,{"error":"not found"}); return
        if self.headers.get_content_type()!="application/json":
            self._json(415,{"error":"JSON required"}); return
        try:
            size=int(self.headers.get("Content-Length","-1"))
        except ValueError:
            size=-1
        if not 0<=size<=2*MAX_BYTES:
            self._json(413,{"error":"invalid size"}); return
        try:
            self.connection.settimeout(5)
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict) or set(body)!={"policy","trace"} or not all(isinstance(v,str) for v in body.values()):
                raise InputError("expected policy and trace strings")
            self._json(200,verify(body["policy"],body["trace"]))
        except (ValueError,UnicodeError,RecursionError,TimeoutError):
            self._json(400,{"status":"INVALID","error":"invalid policy, trace or request"})

def main():
    p=argparse.ArgumentParser(description="Start TraceProof on loopback only")
    p.add_argument("--port",type=int,default=8765)
    args=p.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as server:
        print(f"TraceProof: http://127.0.0.1:{server.server_port}",flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

if __name__=="__main__":
    main()
