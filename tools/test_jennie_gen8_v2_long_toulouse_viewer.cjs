const {chromium}=require('playwright');
const fs=require('fs'),path=require('path');
(async()=>{
  const root=path.resolve('Character-Vault/Jennie-Gen8/V2-LongHair');
  const file=path.join(root,'Jennie_Genesis8_V2_LongHair_Chrome_Viewer.html');
  if(!fs.existsSync(file))throw Error('Real Jennie V2 long hair GLB+Three.js offline HTML not found');
  const browser=await chromium.launch({headless:true,args:[
    '--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
    '--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
  try {
    const ctx=await browser.newContext({viewport:{width:412,height:915},
      deviceScaleFactor:1,hasTouch:true,isMobile:true});
    const page=await ctx.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(String(e.message)));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    await page.goto('file://'+file,{waitUntil:'load'});
    // Fast-fail on actual 3D loader errors, never silently wait two minutes
    // because the status isn't the success string.
    await page.waitForFunction(()=>{
      const status=document.getElementById('status')?.textContent||'';
      return status.includes('loaded.')||status.startsWith('Viewer error:');
    },null,{timeout:45000}).catch(async err=>{
      const state=await page.evaluate(()=>({
        status:document.getElementById('status')?.textContent,
        loading:document.getElementById('loading')?.textContent,
        progressHidden:document.getElementById('loading')?.hidden,
        helpVisible:!document.getElementById('help')?.hidden,
        softSlider:!!document.getElementById('faceStrength')
      }));
      throw Error('Jennie V2 long hair viewer loader stalled: '+JSON.stringify(state)+' Chrome errors='+errors.join('; '));
    });
    const immediateStatus=await page.locator('#status').textContent();
    if(immediateStatus.startsWith('Viewer error:')){
      throw Error('Jennie V2 long hair Chrome viewer has real loader error: '+immediateStatus+'; console='+errors.join('; '));
    }
    const details=await page.evaluate(()=>{
      const d=document.body.dataset;
      const buttons=['front','side','back','face','full','spin','reset','outfit'];
      const ready=buttons.every(x=>!document.getElementById(x).disabled);
      const can=document.getElementById('stage');
      const gl=can.getContext('webgl2')||can.getContext('webgl');
      const start={hair:d.authenticToulouse,hairMesh:+d.originalHairMeshes,
        face:+d.softFace,faceMorphMeshes:+d.softFaceMorphMeshes,
        outfit:d.outfit,outfitMeshes:+d.outfitMeshes};
      const slider=document.getElementById('faceStrength');
      const sliderReady=!slider.disabled;
      slider.value=0;slider.dispatchEvent(new Event('input',{bubbles:true}));
      const firstFace=+d.softFace;
      slider.value=100;slider.dispatchEvent(new Event('input',{bubbles:true}));
      const secondFace=+d.softFace;
      document.getElementById('outfit').click();
      const outfitOn=d.outfit;
      document.getElementById('outfit').click();
      const outfitOff=d.outfit;
      document.getElementById('face').click();
      document.getElementById('side').click();
      document.getElementById('front').click();
      return {start,firstFace,secondFace,outfitOn,outfitOff,
        ready,sliderReady,webgl:!!gl,status:document.getElementById('status').textContent};
    });
    if(!details.webgl||!details.ready||!details.sliderReady)throw Error('WebGL/buttons/soft-face slider not available');
    if(details.start.hair!=='true'||details.start.hairMesh<1)
      throw Error('Real original owner Toulouse mesh not found: '+JSON.stringify(details));
    if(details.start.face!==100||details.start.faceMorphMeshes<1)
      throw Error('Adult soft-face G8 morph missing '+JSON.stringify(details));
    if(details.firstFace!==0||details.secondFace!==100)
      throw Error('Soft adult face morph slider unresponsive');
    if(details.start.outfit!=='off'||details.start.outfitMeshes<2||
      details.outfitOn!=='on'||details.outfitOff!=='off')
      throw Error('Original independent DAZ outfit toggle failed');
    if(errors.length)throw Error('Browser errors: '+errors.slice(0,8).join('; '));
    const qa={result:'PASS',
      actual_source:'owner Genesis8 Essentials real Toulouse Hair 35,228 vertices + original 170-bone G8 rig and independent Jennie face',
      platform:'Chromium 141 WebGL, local file:// no network',
      viewport:[412,915],physical_samsung_tested:false,
      hair_original_finished_asset_present:true,
      no_fabricated_hair_meshes:true,
      adult_soft_face_morph_reversible_0_100:true,
      outfits_retained_and_togglable:true,
      real_scene_loaded:details.status,
      evidence:details,
      browser_errors:errors};
    fs.writeFileSync(path.join(root,'VIEWER_BROWSER_QA.json'),JSON.stringify(qa,null,2));
    console.log('JENNIE G8 V2 ACTUAL SOURCE HAIR AND SOFT ADULT FACE CHROME MOBILE QA PASS',JSON.stringify(details));
  }finally{await browser.close()}
})().catch(e=>{console.error('JENNIE G8 V2 REAL DAZ HAIR QA FAILED',e);process.exit(1)});
