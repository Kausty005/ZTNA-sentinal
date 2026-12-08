// Pure Node.js Zero-Dependency Server for ZTNA Dashboard (ES Module)
// Serves static files on port 3050 and reverse-proxies /api and /ws to FastAPI on port 8090

import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT || 3050);
const BACKEND_HOST = process.env.ZTNA_BACKEND_HOST || '127.0.0.1';
const BACKEND_PORT = Number(process.env.ZTNA_BACKEND_PORT || 8090);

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
server.on('upgrade', (req, socket, head) => {
  socket.on('error', () => {});

  if (req.url.startsWith('/ws')) {
    const proxyHeaders = { ...req.headers };
    proxyHeaders.host = `${BACKEND_HOST}:${BACKEND_PORT}`;

    const proxyReq = http.request({
      hostname: BACKEND_HOST,
      port: BACKEND_PORT,
      path: req.url,
      headers: proxyHeaders,
      method: 'GET'
    });

    proxyReq.on('upgrade', (proxyRes, backendSocket, backendHead) => {
      backendSocket.on('error', () => {});
      socket.on('error', () => {});

      let responseHeaders = `HTTP/1.1 101 Switching Protocols\r\n`;
      for (const [key, value] of Object.entries(proxyRes.headers)) {
        responseHeaders += `${key}: ${value}\r\n`;
      }
      responseHeaders += `\r\n`;
      socket.write(responseHeaders);

      if (backendHead && backendHead.length) {
        socket.write(backendHead);
      }
      if (head && head.length) {
        backendSocket.write(head);
      }

      backendSocket.pipe(socket);
      socket.pipe(backendSocket);
    });

    proxyReq.on('error', () => {
      socket.destroy();
    });

    proxyReq.end();
  } else {
    socket.destroy();
  }
});

server.on('clientError', (err, socket) => {
  socket.destroy();
});

process.on('uncaughtException', (err) => {
  console.warn('Recovered from exception:', err.message);
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`ZTNA Dashboard running at http://localhost:${PORT}`);
  console.log(`Proxying /api and /ws to http://${BACKEND_HOST}:${BACKEND_PORT}`);
});
