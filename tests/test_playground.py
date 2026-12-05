import http.client
import json
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from traceproof.playground import Handler

ROOT=Path(__file__).resolve().parents[1]
class PlaygroundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.worker.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.worker.join()
    def request(self, method, path, body=None, headers=None):
        conn=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=3)
        try:
            conn.request(method,path,body=body,headers=headers or {})
            response=conn.getresponse()
            return response.status,response.read()
        finally: conn.close()
    def check(self,name):
        data=json.dumps({"policy": (ROOT/"examples/policy.json").read_text(),"trace":(ROOT/"examples"/name).read_text()})
        status,body=self.request("POST","/api/verify",data,{"Content-Type":"application/json"})
        self.assertEqual(status,200)
        return json.loads(body)
    def test_page(self):
        status,body=self.request("GET","/")
        self.assertEqual(status,200); self.assertIn(b"TraceProof Playground",body)
    def test_safe(self): self.assertEqual(self.check("valid.jsonl")["status"],"PASS")
    def test_unsafe(self): self.assertEqual(len(self.check("violations.jsonl")["findings"]),5)
    def test_invalid(self):
        self.assertEqual(self.request("POST","/api/verify","{}",{"Content-Type":"application/json"})[0],400)
    def test_host(self): self.assertEqual(self.request("GET","/",headers={"Host":"evil.example"})[0],403)
    def test_origin(self): self.assertEqual(self.request("POST","/api/verify","{}",{"Content-Type":"application/json","Origin":"https://evil.example"})[0],403)
    def test_file_path(self): self.assertEqual(self.request("GET","/../../policy.json")[0],404)
