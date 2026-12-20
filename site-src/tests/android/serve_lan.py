"""Petit serveur local qui compresse (gzip) comme le fait Netlify, pour des mesures Lighthouse plus realistes.
Usage : python tests/serve_gzip.py <dossier> <port>   (ecoute sur le reseau local (Wi-Fi) : a n utiliser que le temps du test sur telephone)"""
import gzip, http.server, io, os, sys, functools
TYPES = ("text/", "application/javascript", "application/json", "image/svg", "application/xml", "application/manifest")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "public, max-age=0")
        super().end_headers()
    def send_head(self):
        path = self.translate_path(self.path)
        ae = self.headers.get("Accept-Encoding", "")
        if "gzip" in ae and os.path.isfile(path):
            ctype = self.guess_type(path)
            if ctype.startswith(TYPES):
                data = gzip.compress(open(path, "rb").read(), 6)
                self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(len(data))); self.end_headers()
                return io.BytesIO(data)
        return super().send_head()
if __name__ == "__main__":
    d, p = sys.argv[1], int(sys.argv[2])
    http.server.ThreadingHTTPServer(("0.0.0.0", p), functools.partial(H, directory=d)).serve_forever()
