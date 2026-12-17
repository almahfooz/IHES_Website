import { createServer } from 'node:http';
import worker from '../dist/server/index.js';

const port = Number(process.env.PORT || 3000);
createServer(async (incoming, outgoing) => {
  try {
    const url = new URL(incoming.url, 'http://127.0.0.1:'+port);
    const request = new Request(url, {method:incoming.method,headers:incoming.headers});
    const response = await worker.fetch(request,{},{waitUntil(){}});
    outgoing.writeHead(response.status,Object.fromEntries(response.headers));
    outgoing.end(Buffer.from(await response.arrayBuffer()));
  } catch {
    outgoing.writeHead(500);
    outgoing.end('Preview unavailable.');
  }
}).listen(port,'0.0.0.0',()=>console.log('IHES preview listening on '+port));
