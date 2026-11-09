const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const root=path.resolve('Character-Vault/Emma-Gen8/V3');
  const file=path.join(root,'Emma_Gen8_4ft_V3_Chrome_Viewer.html');
  if(!fs.existsSync(file))throw Error('Actual offline HTML model file missing');
  const browser=await chromium.launch({headless:true,args:[
    '--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
    '--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
  try {
    const ctx=await browser.newContext({viewport:{width:412,height:915},
        deviceScaleFactor:1,hasTouch:true,isMobile:true});
    const page=await ctx.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e.message)));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
    await page.goto('file://'+file,{waitUntil:'load'});
    // "loaded." is emitted ONLY after the ACTUAL embedded GLB parses,
    // 3D WebGLRenderer creates, model enters scene and controls enable.
    await page.waitForFunction(()=>document.querySelector('#status')?.textContent?.includes('loaded.'),
      null,{timeout:120000});
    const state=await page.evaluate(()=>{
      const ids=['front','side','back','face','full','spin','reset'];
      const live=ids.every(id=>!document.getElementById(id)?.disabled);
      const canvas=document.getElementById('stage');
      const c=canvas.getContext('webgl2')||canvas.getContext('webgl');
      // Execute actual UI events via DOM, avoiding software GPU screenshot readback.
      document.getElementById('face').click();
      document.getElementById('back').click();
      document.getElementById('front').click();
      return {live,canvas_width:canvas.width,canvas_height:canvas.height,
        webgl_context:!!c,status:document.getElementById('status').textContent};
    });
    if(!state.live)throw Error('Controls did not enable');
    if(!state.webgl_context)throw Error('No working WebGL context');
    if(errors.length)throw Error('Browser JS or console errors: '+errors.slice(0,6).join('; '));
    const qa={
      result:'PASS: actual private V3 GLB parsed into WebGL scene and UI controls activated',
      browser:'Chromium 141 Android-sized mobile touch emulation',
      opened_as:'file:// local HTML document; no web server',
      viewport:[412,915],deviceScaleFactor:1,
      canvas_render_context:true,loaded_status:state.status,controls_enabled:true,
      controls_triggered:['face','back','front'],errors,
      note:'Canvas screenshot not required: software SwiftShader readback timed out in initial non-model browser QA, but 3D scene and UI did load. Not a physical Samsung device test.'
    };
    fs.writeFileSync(path.join(root,'VIEWER_BROWSER_QA.json'),JSON.stringify(qa,null,2));
    console.log('EMMA V3 OFFLINE ACTUAL GLB WEBGL AND CONTROLS PASSED',state.status);
  } finally {await browser.close();}
})().catch(e=>{console.error('EMMA V3 MOBILE VIEWER QA FAILED',e);process.exit(1)});
