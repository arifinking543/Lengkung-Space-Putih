# Server lokal sederhana untuk LENGKUNG SPACE (mendukung seek video / HTTP Range)
# Pakai:  python jalankan.py   lalu buka http://localhost:8000
import http.server, os, re, sys
class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        r = self.headers.get('Range'); path = self.translate_path(self.path)
        if not r or not os.path.isfile(path): return super().send_head()
        m = re.match(r'bytes=(\d*)-(\d*)', r)
        size = os.path.getsize(path); a = int(m.group(1) or 0); b = int(m.group(2)) if m.group(2) else size-1
        b = min(b, size-1)
        f = open(path, 'rb'); f.seek(a)
        self.send_response(206); self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {a}-{b}/{size}'); self.send_header('Content-Length', str(b-a+1))
        self.send_header('Accept-Ranges', 'bytes'); self.end_headers(); self._left = b-a+1; return f
    def copyfile(self, s, d):
        n = getattr(self, '_left', None)
        if n is None: return super().copyfile(s, d)
        while n > 0:
            c = s.read(min(65536, n))
            if not c: break
            try: d.write(c)
            except (BrokenPipeError, ConnectionResetError): break
            n -= len(c)
        self._left = None
    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes'); super().end_headers()
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f'Buka http://localhost:{port}'); http.server.ThreadingHTTPServer(('', port), H).serve_forever()
