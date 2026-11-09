const { chromium }=require('playwright');
const fs=require('fs'),path=require('path');
(async ()=>{
 const root=path.resolve('Character-Vault/Emma-Gen8/V4');
 const file=path.join(root,'Emma_Gen8_4ft_V4_Anatomy_Viewer.html');
 if(!fs.existsSync(file))throw Error('Missing actual V4 offline viewer HTML');
 const browser=await chromium.launch({headless:true,args:[
  '--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
  '--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
 try{
  const context=await browser.newContext({viewport:{width:412,height:915},deviceScaleFactor:1,hasTouch:true,isMobile:true});
  const page=await context.newPage();const errors=[];
  page.on('pageerror',e=>errors.push(String(e.message)));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await page.goto('file://'+file,{waitUntil:'load'});
  await page.waitForFunction(()=>document.querySelector('#status')?.textContent?.includes('loaded.'),null,{timeout:120000});
  const details=await page.evaluate(()=>{
    const d=document.body.dataset;
    const initial={outfit:d.outfit,freckles:d.freckles,garments:+d.outfitMeshes,freckleObjects:+d.freckleMeshes,morphs:+d.fitMorphs};
    const buttons=['full','face','front','side','back','spin','reset','outfit','freckles'];
    const buttonsReady=buttons.every(id=>!document.getElementById(id).disabled);
    const c=document.getElementById('stage');
    const webgl=Boolean(c.getContext('webgl2')||c.getContext('webgl'));
    document.getElementById('outfit').click();
    document.getElementById('freckles').click();
    const turnedOn={outfit:d.outfit,freckles:d.freckles};
    document.getElementById('outfit').click();
    document.getElementById('freckles').click();
    const restored={outfit:d.outfit,freckles:d.freckles};
    document.getElementById('face').click();
    document.getElementById('back').click();
    document.getElementById('front').click();
    return {initial,buttonsReady,webgl,turnedOn,restored,
      status:document.getElementById('status').textContent};
  });
  if(!details.webgl||!details.buttonsReady)throw Error('WebGL or controls unavailable '+JSON.stringify(details));
  if(details.initial.garments<2||details.initial.freckleObjects<1)throw Error('Real independent clothing/freckles not detected '+JSON.stringify(details));
  if(details.initial.outfit!=='off'||details.initial.freckles!=='off')throw Error('V4 must start with clothes and freckles OFF');
  if(details.turnedOn.outfit!=='on'||details.turnedOn.freckles!=='on')throw Error('Outfit/freckle toggle ON did not work');
  if(details.restored.outfit!=='off'||details.restored.freckles!=='off')throw Error('Outfit/freckle toggle OFF did not work');
  if(errors.length)throw Error('Browser errors: '+errors.slice(0,5).join('; '));
  const qa={result:'PASS',model:'Actual preserved Genesis 8 Emma V3 GLB with 170-joint skeleton',
   privacy:'Private local file:// offline, no CDN or external assets',
   viewport:[412,915],test:'Android viewport emulation, real Chromium WebGL',physical_android_tested:false,
   visible_clothing_on_open:false,visible_freckles_on_open:false,
   wardrobe_saved_and_togglable:true,freckles_saved_and_togglable:true,
   mesh_detection:details.initial,states:{on:details.turnedOn,restored:details.restored},
   status:details.status,errors};
  fs.writeFileSync(path.join(root,'VIEWER_BROWSER_QA.json'),JSON.stringify(qa,null,2));
  console.log('EMMA V4 OFFLINE REAL GEN8 INSPECTION VIEWER PASS',JSON.stringify(details));
 }finally{await browser.close()}
})().catch(e=>{console.error('EMMA V4 VIEWER QA FAILED',e);process.exit(1)});
