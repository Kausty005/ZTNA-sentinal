// Pure Node.js Zero-Dependency Server for ZTNA Dashboard (ES Module)
// Serves static files on port 3050 and reverse-proxies /api and /ws to FastAPI on port 8090

import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const parsePort = (rawValue, fallbackPort) => {
  if (rawValue === undefined || rawValue === null || String(rawValue).trim() === '') {
    return fallbackPort;
  }
  const parsed = Number.parseInt(String(rawValue).trim(), 10);
  if (!Number.isInteger(parsed) || parsed < 1 || parsed > 65535) {
    return fallbackPort;
  }
  return parsed;
};

const PORT = parsePort(process.env.PORT, 3050);
const BACKEND_HOST = (process.env.ZTNA_BACKEND_HOST || process.env.BACKEND_HOST || '127.0.0.1').trim() || '127.0.0.1';
const BACKEND_PORT = parsePort(process.env.ZTNA_BACKEND_PORT ?? process.env.BACKEND_PORT, 8090);

const MIME_TYPES = {
  '.html': 'text/html',
  '.js': 'application/javascript',
  '.jsx': 'text/babel',
  '.mjs': 'application/javascript',
  '.css': 'text/css',
  '.json': 'application/json',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon'
};

const server = http.createServer((req, res) => {
  req.on('error', () => {});
  res.on('error', () => {});

  // Proxy /api requests to FastAPI backend
  if (req.url.startsWith('/api')) {
    const options = {
      hostname: BACKEND_HOST,
      port: BACKEND_PORT,
      path: req.url,
      method: req.method,
      headers: req.headers
    };

    const proxyReq = http.request(options, (proxyRes) => {
      res.writeHead(proxyRes.statusCode, proxyRes.headers);
      proxyRes.pipe(res, { end: true });
    });

    proxyReq.on('error', (err) => {
      if (!res.headersSent) {
        res.writeHead(502, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'ZTNA Backend Controller offline', detail: err.message }));
      }
    });

    req.pipe(proxyReq, { end: true });
    return;
  }

  // Serve static files
  let safePath = req.url.split('?')[0];
  if (safePath === '/' || safePath === '') {
    safePath = '/index.html';
  }

  let filePath = path.join(__dirname, safePath);
  
  if (!fs.existsSync(filePath)) {
    filePath = path.join(__dirname, 'index.html');
  }

  const ext = path.extname(filePath).toLowerCase();
  const contentType = MIME_TYPES[ext] || 'application/octet-stream';

  fs.readFile(filePath, (err, content) => {
    if (err) {
      if (!res.headersSent) {
        res.writeHead(500);
        res.end('Internal Server Error: ' + err.code);
      }
    } else {
      res.writeHead(200, { 'Content-Type': contentType });
      res.end(content, 'utf-8');
    }
  });
});

// Proxy WebSocket upgrade
const writeUpgradeHttpError = (socket, statusCode, statusMessage) => {
  if (!socket || socket.destroyed || !socket.writable) return;
  const safeCode = Number.isInteger(statusCode) ? statusCode : 502;
  const safeReason = String(statusMessage || 'Bad Gateway').replace(/[\r\n]/g, ' ').slice(0, 64);
  try {
    socket.write(
      `HTTP/1.1 ${safeCode} ${safeReason}\r\n` +
      `Connection: close\r\n` +
      `Cache-Control: no-store\r\n` +
      `Content-Length: 0\r\n\r\n`
    );
  } catch {}
  try {
    socket.end();
  } catch {
    try { socket.destroy(); } catch {}
  }
};

const sanitizeHttpHeaderPart = (val) => String(val ?? '').replace(/[\r\n]/g, '');

server.on('upgrade', (req, socket, head) => {
  socket.on('error', () => {});

  const requestPath = (req.url || '').split('?')[0];
  if (!requestPath.startsWith('/ws')) {
    writeUpgradeHttpError(socket, 404, 'Not Found');
    return;
  }

  let settled = false;
  const proxyHeaders = { ...req.headers };
  proxyHeaders.host = `${BACKEND_HOST}:${BACKEND_PORT}`;

  const proxyReq = http.request({
    hostname: BACKEND_HOST,
    port: BACKEND_PORT,
    path: req.url,
    headers: proxyHeaders,
    method: 'GET'
  });

  proxyReq.setTimeout(10000, () => {
    if (settled) return;
    settled = true;
    writeUpgradeHttpError(socket, 504, 'Gateway Timeout');
    proxyReq.destroy();
  });

  // Upstream rejected upgrade with HTTP response (e.g., 401/403 before websocket.accept())
  proxyReq.on('response', (proxyRes) => {
    proxyRes.resume();
    if (settled) return;
    settled = true;
    proxyReq.setTimeout(0);
    const statusCode = proxyRes.statusCode && proxyRes.statusCode >= 400 ? proxyRes.statusCode : 403;
    const statusMessage = proxyRes.statusMessage || 'Forbidden';
    writeUpgradeHttpError(socket, statusCode, statusMessage);
  });

  proxyReq.on('upgrade', (proxyRes, backendSocket, backendHead) => {
    if (settled) {
      try { backendSocket.destroy(); } catch {}
      return;
    }
    settled = true;
    proxyReq.setTimeout(0);

    const teardown = () => {
      try { if (!backendSocket.destroyed) backendSocket.destroy(); } catch {}
      try { if (!socket.destroyed) socket.destroy(); } catch {}
    };
    backendSocket.on('error', teardown);
    socket.on('error', teardown);
    backendSocket.on('close', () => {
      try { if (!socket.destroyed) socket.end(); } catch {}
    });
    socket.on('close', () => {
      try { if (!backendSocket.destroyed) backendSocket.end(); } catch {}
    });

    if (socket.destroyed || !socket.writable) {
      teardown();
      return;
    }

    let responseHeaders = 'HTTP/1.1 101 Switching Protocols\r\n';
    for (const [key, value] of Object.entries(proxyRes.headers || {})) {
      const safeKey = sanitizeHttpHeaderPart(key);
      if (Array.isArray(value)) {
        for (const item of value) {
          responseHeaders += `${safeKey}: ${sanitizeHttpHeaderPart(item)}\r\n`;
        }
      } else if (value !== undefined) {
        responseHeaders += `${safeKey}: ${sanitizeHttpHeaderPart(value)}\r\n`;
      }
    }
    responseHeaders += '\r\n';

    try {
      socket.write(responseHeaders);
      if (backendHead && backendHead.length) {
        socket.write(backendHead);
      }
      if (head && head.length) {
        backendSocket.write(head);
      }
      backendSocket.pipe(socket);
      socket.pipe(backendSocket);
    } catch {
      teardown();
    }
  });

  proxyReq.on('error', () => {
    if (settled) return;
    settled = true;
    writeUpgradeHttpError(socket, 502, 'Bad Gateway');
  });

  proxyReq.end();
});

server.on('clientError', (err, socket) => {
  socket.destroy();
});

process.on('uncaughtException', (err) => {
  console.warn('Recovered from exception:', err && err.name ? err.name : 'Error');
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`ZTNA Dashboard running at http://localhost:${PORT}`);
  console.log(`Proxying /api and /ws to http://${BACKEND_HOST}:${BACKEND_PORT}`);
});
