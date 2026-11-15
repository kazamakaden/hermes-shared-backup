// Minimal zero-dependency web server (Node built-ins only) — demo app for VPS hosting.
const http = require('http');
const fs = require('fs');
const path = require('path');
const os = require('os');

const PORT = process.env.PORT || 8080;
const ROOT = path.join(__dirname, 'public');
const startedAt = Date.now();
let visits = 0;

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon',
  '.json': 'application/json; charset=utf-8',
};

function json(res, code, obj) {
  const body = JSON.stringify(obj, null, 2);
  res.writeHead(code, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'Access-Control-Allow-Origin': '*',
  });
  res.end(body);
}

// true when p is ROOT itself or strictly inside ROOT (prefix alone is not enough)
function insideRoot(p) {
  return p === ROOT || p.startsWith(ROOT + path.sep);
}

function notFound(res) {
  res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end('<h1 style="font-family:system-ui">404 — not found</h1>');
}

const server = http.createServer((req, res) => {
  try {
    const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const p = url.pathname;

    if (p === '/health') {
      return json(res, 200, {
        status: 'ok',
        uptime_seconds: Math.round((Date.now() - startedAt) / 1000),
        visits,
        host: os.hostname(),
        port: PORT,
        time: new Date().toISOString(),
      });
    }

    if (p === '/api/info') {
      return json(res, 200, {
        app: 'vps-webdemo',
        node: process.version,
        platform: `${os.platform()} ${os.release()} (${os.arch()})`,
        cpus: os.cpus().length,
        memory_total_mb: Math.round(os.totalmem() / 1048576),
        memory_free_mb: Math.round(os.freemem() / 1048576),
        load: os.loadavg().map((n) => Number(n.toFixed(2))),
        started_at: new Date(startedAt).toISOString(),
        uptime_seconds: Math.round((Date.now() - startedAt) / 1000),
        visits,
      });
    }

    if (p === '/api/visit' && req.method === 'POST') {
      visits += 1;
      return json(res, 200, { visits, at: new Date().toISOString() });
    }

    // static files — decode failure must not kill the process
    let rel;
    try {
      rel = decodeURIComponent(p === '/' ? '/index.html' : p);
    } catch {
      return json(res, 400, { error: 'bad request' });
    }

    const target = path.resolve(ROOT, '.' + path.posix.normalize(rel));
    if (!insideRoot(target)) return json(res, 403, { error: 'forbidden' });

    // realpath first: blocks symlinks that point outside public/
    fs.realpath(target, (rerr, real) => {
      if (rerr) {
        // a missing file is a 404, not a permission problem
        if (rerr.code === 'ENOENT' || rerr.code === 'ENOTDIR') return notFound(res);
        return json(res, 403, { error: 'forbidden' });
      }
      if (!insideRoot(real)) return json(res, 403, { error: 'forbidden' });
      fs.readFile(real, (err, data) => {
        if (err) return notFound(res);
        res.writeHead(200, {
          'Content-Type': MIME[path.extname(real)] || 'application/octet-stream',
          'Cache-Control': 'no-cache',
        });
        res.end(data);
      });
    });
  } catch (err) {
    // last resort: never let a malformed request take the process down
    try {
      return json(res, 400, { error: 'bad request' });
    } catch {
      try { res.destroy(); } catch { /* ignore */ }
    }
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`vps-webdemo listening on 0.0.0.0:${PORT}`);
});
