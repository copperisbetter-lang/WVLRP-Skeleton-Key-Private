#!/usr/bin/env node
/** Actual Chromium 3D render QA. Confirms BEFORE/AFTER buttons really change
 * Eve's rendered head and writes screenshot pairs for owner inspection.
 * This is not a substitute for owner visual approval on Samsung.
 */
const fs=require('fs');
const path=require('path');
const {pathToFileURL}=require('url');
const {chromium}=require('playwright');
const {PNG}=require('pngjs');
const root=path.resolve('Character-Vault/Eve-JennieFace-Experiment/V2');
const file=path.join(root,'Eve_Jennie_Visible_Face_V2_COMPARE_3D_Viewer.html');
const output=path.join(root,'QA');
fs.mkdirSync(output,{recursive:true});
(async ()=>{
  const browser=await chromium.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  try{
    const page=await browser.newPage({viewport:{width:700,height:900},deviceScaleFactor:1});
    page.setDefaultTimeout(110000);
    const errors=[];page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error')errors.push('console: '+m.text().slice(0,500))});
    await page.goto(pathToFileURL(file).toString(),{waitUntil:'domcontentloaded',timeout:110000});
    await page.waitForFunction(()=>window.__eveJennieState?.loaded===true,{timeout:110000});
    let initial=await page.evaluate(()=>window.__eveJennieState);
    if(initial.modifiedHeadVertices<1500||initial.maxVertexDeltaMm<8)throw Error('Missing head morphed geometry '+JSON.stringify(initial));
    await page.locator('#hair').click(); // head mesh visible without hair concealing it
    await page.locator('#head').click();
    await page.locator('#after').click();
    await page.waitForTimeout(350);
    await page.screenshot({path:path.join(output,'V2_AFTER_FACE_NO_HAIR.png')});
    const afterState=await page.evaluate(()=>window.__eveJennieState);
    if(afterState.mode!=='after')throw Error('After button did not select after mesh');
    await page.locator('#before').click();
    await page.waitForTimeout(350);
    await page.screenshot({path:path.join(output,'ORIGINAL_EVE_BEFORE_FACE_NO_HAIR.png')});
    const beforeState=await page.evaluate(()=>window.__eveJennieState);
    if(beforeState.mode!=='before')throw Error('Before button did not update real 3D face mesh');
    const a=PNG.sync.read(fs.readFileSync(path.join(output,'V2_AFTER_FACE_NO_HAIR.png')));
    const b=PNG.sync.read(fs.readFileSync(path.join(output,'ORIGINAL_EVE_BEFORE_FACE_NO_HAIR.png')));
    if(a.width!==b.width||a.height!==b.height)throw Error('Screenshots unequal size');
    let sum=0,changed=0,max=0;
    const roi={x1:160,x2:540,y1:180,y2:780};
    for(let y=roi.y1;y<roi.y2;y++)for(let x=roi.x1;x<roi.x2;x++){
      const ix=4*(y*a.width+x);
      let d=Math.max(Math.abs(a.data[ix]-b.data[ix]),Math.abs(a.data[ix+1]-b.data[ix+1]),Math.abs(a.data[ix+2]-b.data[ix+2]));
      sum+=d;max=Math.max(max,d);if(d>12)changed++;
    }
    // Standalone 3D screenshot check: must be a real visible change, not merely
    // a changed file hash. Detects accidental old GLB or broken head toggle.
    const report={
      result:changed>600?'PASS':'INSUFFICIENT_VISIBLE_RENDER_DIFFERENCE',
      originalSha256:'ba6987bb14815e6e74f1d453cf8f4afc13442ce6d56c95db86f5dc423eb7b2a6',
      rendered_webgl:true,browser:'Chromium headless',stateAfter:afterState,stateBefore:beforeState,
      roi,changed_pixels_gt12:changed,mean_maxchannel_difference:sum/((roi.x2-roi.x1)*(roi.y2-roi.y1)),
      max_pixel_difference:max,errors,images:['V2_AFTER_FACE_NO_HAIR.png','ORIGINAL_EVE_BEFORE_FACE_NO_HAIR.png'],
      owner_samsung_test_completed:false
    };
    fs.writeFileSync(path.join(output,'BROWSER_RENDER_QA.json'),JSON.stringify(report,null,2));
    console.log('EVE_JENNIE_V2_3D_BROWSER_RENDER_AUDIT '+JSON.stringify(report));
    if(changed<=600)throw Error('BEFORE vs AFTER actual 3D face screenshot not visibly different');
    if(errors.length)console.log('BROWSER_LOGS '+JSON.stringify(errors));
  }finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1)});
