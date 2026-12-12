const chunkSize=512*1024, maxBytes=8*1024*1024;
const keyPattern=/^wardrobe\/[a-z0-9_]{3,24}\/[a-f0-9]{32}\.glb$/;
export function outfitsInD1(db) {
 const check=key=>{if(!keyPattern.test(key))throw new Error('Invalid outfit key');};
 return {
  async put(key, bytes) {
   check(key);
   if(!(bytes instanceof Uint8Array)||!bytes.length||bytes.length>maxBytes)throw Error('Invalid outfit size');
   const pending=[];
   for(let i=0;i<bytes.length;i+=chunkSize)pending.push(db.prepare('INSERT INTO wild_test_outfit_chunks (object_key, part, bytes) VALUES (?,?,?)').bind(key,i/chunkSize,bytes.slice(i,i+chunkSize).buffer));
   await db.batch(pending);
  },
  async get(key) {
   check(key);
   const count=await db.prepare('SELECT COUNT(*) AS n FROM wild_test_outfit_chunks WHERE object_key=?').bind(key).first();
   if(!count?.n||count.n>maxBytes/chunkSize)return null;
   let next=0;
   return {body:new ReadableStream({async pull(ctrl){
    if(next===count.n){ctrl.close();return;}
    try{
     const row=await db.prepare('SELECT bytes FROM wild_test_outfit_chunks WHERE object_key=? AND part=?').bind(key,next).first();
     if(!row||!row.bytes)throw Error('Stored outfit is incomplete');
     ctrl.enqueue(new Uint8Array(row.bytes));next++;
    }catch(e){ctrl.error(e);}
   }})};
  },
  delete(key) {
   check(key);
   return db.prepare('DELETE FROM wild_test_outfit_chunks WHERE object_key=?').bind(key).run();
  }
 };
}
