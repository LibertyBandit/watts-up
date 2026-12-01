from http.server import HTTPServer, BaseHTTPRequestHandler
import os, re, tempfile
# Test helper: lets a page in the browser pane POST a generated file (e.g. a Word report) to disk so Word can open it.
# Saves into UPLOAD_DIR (default: the system temp folder). Run: py -3 tools/test-upload-server.py   (listens on port 3132)
# This computer only: it listens on 127.0.0.1, and a web page may post only if it was itself served from this computer.
OUT=os.environ.get('UPLOAD_DIR',tempfile.gettempdir())
LOCAL_ORIGIN=re.compile(r'http://(localhost|127\.0\.0\.1)(:\d+)?\Z')
class H(BaseHTTPRequestHandler):
    def _allowed(self):
        # A browser names the page's origin on every cross-origin POST; no Origin means a local program such as curl.
        o=self.headers.get('Origin')
        return o is None or bool(LOCAL_ORIGIN.match(o))
    def _reply(self,code,body=b''):
        self.send_response(code)
        o=self.headers.get('Origin')
        if o and self._allowed():
            self.send_header('Access-Control-Allow-Origin',o); self.send_header('Access-Control-Allow-Headers','*'); self.send_header('Access-Control-Allow-Methods','POST,OPTIONS')
        self.end_headers()
        if body: self.wfile.write(body)
    def do_OPTIONS(self):
        self._reply(204 if self._allowed() else 403)
    def do_POST(self):
        n=int(self.headers.get('Content-Length',0)); data=self.rfile.read(n)
        if not self._allowed():
            return self._reply(403,b'refused')
        name=os.path.basename(self.path.strip('/')) or 'upload.bin'
        open(os.path.join(OUT,name),'wb').write(data)
        self._reply(200,b'ok')
HTTPServer(('127.0.0.1',3132),H).serve_forever()
