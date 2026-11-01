"use strict";
const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const partCount = 15;
const parts = Array.from({length:partCount}, (_,i)=>fs.readFileSync(path.join(__dirname,"parts",String(i).padStart(2,"0")+".part")));
const page = Buffer.concat(parts);
const sum = crypto.createHash("sha256").update(page).digest("hex");
const expectedHash = "9b38b5c5dbe85d77342efa8b6dbff294a7ada5d8ebb46748f0af23c5d1b10f69";
if (sum !== expectedHash) throw Error("Bev 36C model integrity mismatch: "+sum);
if (page.length!==24356338) throw Error("Unexpected viewer size "+page.length);
const token = process.env.BEV_VIEWER_TOKEN || "";
const deny = (res,status=404)=>{
  res.writeHead(status,{"Content-Type":"text/plain; charset=utf-8","Cache-Control":"no-store","X-Robots-Tag":"noindex,nofollow"});res.end(status===503?"Viewer not configured":"Not found");
};
http.createServer((req,res)=>{
  if(req.method!=="GET" && req.method!=="HEAD")return deny(res);
  if(token.length<40) return deny(res,503);
  const pathname=(req.url||"").split("?")[0];
  const received=Buffer.from(pathname);
  const expected=Buffer.from("/v/"+token);
  if(received.length!==expected.length || !crypto.timingSafeEqual(received,expected))return deny(res);
  res.writeHead(200,{
    "Content-Type":"text/html; charset=utf-8",
    "Content-Length":String(page.length),
    "Cache-Control":"private, no-store",
    "Referrer-Policy":"no-referrer",
    "X-Robots-Tag":"noindex, nofollow",
    "X-Content-Type-Options":"nosniff",
    "Cross-Origin-Resource-Policy":"same-origin"
  });
  if(req.method==="HEAD")return res.end();
  res.end(page);
}).listen(Number(process.env.PORT)||3000,"0.0.0.0",()=>{
  console.log("Private Bev 36C viewer running; viewer integrity verified");
});