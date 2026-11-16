import http from "node:http";
import fs from "node:fs";
import path from "node:path";
const dir="Character-Vault/Cecil-1";
const secret=fs.readFileSync(path.join(dir,"stage24-secure-pages/STAGE24_VIEWER_KEY_PRIVATE.txt"),"utf8").trim();
if(!/^[a-f0-9]{64}$/.test(secret))throw new Error("Missing private viewer access key");
const viewer=path.join(dir,"stage24-cut-model-and-viewer/Dad_Stage24_Original_Dad_Shoulder_G9_CUT_3D_Viewer.html");
if(!fs.existsSync(viewer))throw new Error("Original Stage24 model viewer missing");
const port=Number(process.env.PORT||3000);
const server=http.createServer((req,res)=>{
  res.setHeader("Cache-Control","private, no-store, max-age=0");
  res.setHeader("X-Robots-Tag","noindex, nofollow, noarchive");
  res.setHeader("X-Content-Type-Options","nosniff");
  res.setHeader("Referrer-Policy","no-referrer");
  res.setHeader("Content-Security-Policy","frame-ancestors 'none'");
  const pathname=new URL(req.url||"/", "http://localhost").pathname;
  if(req.method!=="GET"||pathname!=="/dad-stage24/"+secret){
    res.writeHead(404,{"Content-Type":"text/plain; charset=utf-8"});
    res.end("Viewer not found");return;
  }
  res.writeHead(200,{"Content-Type":"text/html; charset=utf-8"});
  fs.createReadStream(viewer).pipe(res);
});
server.listen(port,"0.0.0.0",()=>console.log("Private Dad Stage24 viewer listening on port",port));
