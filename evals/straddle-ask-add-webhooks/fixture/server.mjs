import { createServer } from 'node:http';

createServer((request, response) => {
  if (request.url === '/health') {
    response.end('ok');
    return;
  }
  response.writeHead(404).end();
}).listen(3000, '127.0.0.1');
