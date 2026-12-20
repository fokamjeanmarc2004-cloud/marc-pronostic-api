// Serveur local HTTP/2 + gzip (comme Netlify) pour des mesures Lighthouse realistes. Ecoute 127.0.0.1 seulement.
// Usage : node tests/serve_h2.js <dossier> <port> <cle.pem> <cert.pem>
const http2 = require('http2'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const [dir, port, keyf, certf] = process.argv.slice(2);
const T = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'application/javascript; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.woff2':'font/woff2','.ico':'image/x-icon','.xml':'application/xml','.webmanifest':'application/manifest+json','.txt':'text/plain; charset=utf-8','.gif':'image/gif','.mp4':'video/mp4'};
const GZ = new Set(['.html','.css','.js','.json','.svg','.xml','.webmanifest','.txt','.ico']);
const cache = new Map();
const srv = http2.createSecureServer({ key: fs.readFileSync(keyf), cert: fs.readFileSync(certf), allowHTTP1: true }, (req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(dir, p); if (!f.startsWith(path.resolve(dir)) && !path.resolve(f).startsWith(path.resolve(dir))) { res.writeHead(403); return res.end(); }
  fs.readFile(f, (e, data) => {
    if (e) { res.writeHead(404, {'content-type':'text/plain'}); return res.end('404'); }
    const ext = path.extname(f).toLowerCase(); const h = {'content-type': T[ext] || 'application/octet-stream', 'cache-control': 'public, max-age=0, must-revalidate'};
    if (GZ.has(ext) && /gzip/.test(req.headers['accept-encoding'] || '')) {
      let z = cache.get(f + data.length); if (!z) { z = zlib.gzipSync(data, {level: 6}); cache.set(f + data.length, z); }
      h['content-encoding'] = 'gzip'; h['content-length'] = z.length; res.writeHead(200, h); return res.end(z);
    }
    h['content-length'] = data.length; res.writeHead(200, h); res.end(data);
  });
});
srv.listen(+port, '127.0.0.1', () => console.log('h2 ' + port));
