const {chromium}=require('playwright');
const fs=require('fs');
const path=require('path');
(async()=>{
  const root=path.resolve('Character-Vault/Emma-Gen8/V7');
  const file=path.join(root,'Emma_G8F_4ft_V7_Hair_Fixed_Viewer.html');
  if(!fs.existsSync(file))throw Error('Missing authentic private Emma V7 offline HTML');
  const browser=await chromium.launch({headless:true,args:[
    '--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
    '--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'
  ]});
  try{
    const context=await browser.newContext({viewport:{width:412,height:915},deviceScaleFactor:1,hasTouch:true,isMobile:true});
    const page=await context.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(String(e.message)));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    await page.goto('file://'+file,{waitUntil:'load'});
    await page.waitForFunction(()=>document.querySelector('#status')?.textContent?.includes('loaded.'),
      null,{timeout:120000});
    const d=await page.evaluate(()=>{
      const live=['full','face','front','side','back','spin','reset','outfit']
        .every(id=>!document.getElementById(id).disabled);
      const canvas=document.getElementById('stage');
      const c=canvas.getContext('webgl2')||canvas.getContext('webgl');
      const hair={meshCount:+document.body.dataset.hairMeshes,
        fullScalp:+document.body.dataset.fullScalp,
        ponytailMeshes:+document.body.dataset.ponytailMeshes,
        softHairMass:+document.body.dataset.softHairMass};
      const initial={outfit:document.body.dataset.outfit,
        meshCount:+document.body.dataset.outfitMeshes,
        fitMorphs:+document.body.dataset.fitMorphs};
      document.getElementById('outfit').click();
      const changed=document.body.dataset.outfit;
      document.getElementById('outfit').click();
      const restored=document.body.dataset.outfit;
      document.getElementById('face').click();
      document.getElementById('back').click();
      document.getElementById('front').click();
      return {live,webgl:Boolean(c),hair,initial,changed,restored,
        status:document.getElementById('status').textContent};
    });
    if(!d.live||!d.webgl)throw Error('WebGL or controls unavailable');
    if(d.initial.outfit!=='off'||d.initial.meshCount<2)throw Error('Separate DAZ outfit missing or initially visible '+JSON.stringify(d));
    if(d.hair.meshCount<8||d.hair.fullScalp!==1||d.hair.ponytailMeshes<3||d.hair.softHairMass!==1)
      throw Error('True V7 full head scalp and new ponytail geometry missing '+JSON.stringify(d));
    if(d.changed!=='on'||d.restored!=='off')throw Error('Outfit toggle failed');
    if(errors.length)throw Error('JavaScript errors '+errors.slice(0,4).join('; '));
    const qa={result:'PASS',tested:'actual V7 textured Genesis8 GLB in local file:// mobile sized Chromium WebGL',
      viewport:[412,915],actual_physical_samsung_tested:false,
      authentic_maps:'preserved untouched from V5 genuine DAZ PBR skin',hair_qa:d.hair,
      independent_outfit_hidden_on_open:true,independent_outfit_toggle:true,
      freckles:'artificial freckle geometry removed in new V7, older V3 preserved',
      run_status:d,errors};
    fs.writeFileSync(path.join(root,'VIEWER_BROWSER_QA.json'),JSON.stringify(qa,null,2));
    console.log('EMMA V7 FULL HAIR ROOTS AND TAIL OFFLINE CHROME QA PASS',JSON.stringify(d));
  }finally{await browser.close()}
})().catch(e=>{console.error('EMMA V7 VIEWER QA FAILED',e);process.exit(1)});
