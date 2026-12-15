import {createServer} from 'node:http';
import {readFileSync} from 'node:fs';
import recipe from './api/recipe.mjs';

const port = Number(process.env.PORT || 8000);
createServer((req,res) => {
  const path = req.url.split('?')[0];
  if (path === '/api/recipe') return recipe(req,res);
  if (path !== '/' && path !== '/index.html') return res.writeHead(404).end();
  res.writeHead(200, {'Content-Type':'text/html; charset=utf-8'});
  res.end(readFileSync(new URL('./index.html',import.meta.url)));
}).listen(port,'127.0.0.1',()=>console.log('Cheffy at http://localhost:'+port));
