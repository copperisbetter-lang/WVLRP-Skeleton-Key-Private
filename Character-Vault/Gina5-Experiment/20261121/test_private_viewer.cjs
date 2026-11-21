// Browser-only private QA; no screenshots or source models sent to external services.
const fs=require('node:fs');
const {chromium}=require('playwright');
(async()=>{
  const out=process.argv[2]||'viewer_mobile_qa.json';
  const browser=await chromium.launch({headless:true,args:[
    '--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
    '--enable-unsafe-swiftshader','--disable-gpu-sandbox']});
  const page=await browser.newPage({viewport:{width:393,height:852},deviceScaleFactor:1,
    isMobile:true,hasTouch:true});
  const qa={mode:'Mobile viewport simulation on private CI browser, NOT a real Android device',
    loaded:false,garmentParts:0,clips:0,variantTests:[],animationMenuTest:false,
    canvasPresent:false,errors:[]};
  page.on('pageerror',e=>qa.errors.push('Page error: '+e.message));
  await page.goto('http://127.0.0.1:8765/viewer_private_candidate.html',{waitUntil:'domcontentloaded',timeout:60000});
  await page.waitForFunction(()=>window.Gina5ViewerQA&&(window.Gina5ViewerQA.loaded||window.Gina5ViewerQA.error),
    null,{timeout:120000});
  let state=await page.evaluate(()=>({...window.Gina5ViewerQA}));
  qa.loaded=state.loaded;qa.garmentParts=state.garmentParts;qa.clips=state.clips;
  if(state.error)qa.errors.push(state.error);
  qa.canvasPresent=await page.locator('#view canvas').count()>0;
  if(!qa.loaded||qa.garmentParts!==6||qa.clips!==77)throw Error('Actual model viewer not verified '+JSON.stringify(qa));
  const variants=['Original gold','American flag','Solid white','Solid red','Solid blue','Solid pink'];
  for(const name of variants){
    await page.locator('#variant').selectOption({label:name});
    await page.waitForFunction(v=>window.Gina5ViewerQA.variant===v || !!window.Gina5ViewerQA.error,name,{timeout:15000});
    const st=await page.evaluate(()=>({...window.Gina5ViewerQA}));
    qa.variantTests.push({name,passed:st.variant===name&&!st.error});
    if(st.error||st.variant!==name)throw Error('Failed variant '+name+': '+st.error);
  }
  await page.locator('#animation').selectOption({index:2});
  qa.animationMenuTest=(await page.locator('#animation').inputValue())!=='-1';
  await page.locator('[data-side="back"]').click();
  await page.locator('[data-side="front"]').click();
  await page.locator('#pause').click();
  await page.locator('#pause').click();
  // Reset to unanimated bind pose for clear clothing review frames.
  await page.locator('#animation').selectOption({value:'-1'});
  await page.waitForTimeout(500);
  const dir='Character-Vault/Gina5-Experiment/20261121/reviews';
  fs.mkdirSync(dir,{recursive:true});
  const shots=[
    {name:'Original gold',view:'front',file:'Gina5_V3_gold_front.png'},
    {name:'American flag',view:'back',file:'Gina5_V3_flag_back.png'},
    {name:'Solid pink',view:'left',file:'Gina5_V3_pink_side.png'}
  ];
  qa.reviewScreenshots=[];
  for(const shot of shots){
    await page.locator('#variant').selectOption({label:shot.name});
    await page.waitForFunction(v=>window.Gina5ViewerQA.variant===v && !window.Gina5ViewerQA.error,shot.name,{timeout:15000});
    await page.locator('[data-side="'+shot.view+'"]').click();
    await page.waitForTimeout(250);
    const path=require('node:path').join(dir,shot.file);
    await page.screenshot({path,fullPage:false});
    qa.reviewScreenshots.push(path);
  }

  qa.status='PASS: real source opened in headless mobile-size Chromium, six variants switch and animation selection responds';
  qa.limitations=['No physical Android device was tested','No private public web hosting or one-tap owner link created',
    'Browser render interaction does not establish body/garment collision-free deformation'];
  fs.mkdirSync(require('node:path').dirname(out),{recursive:true});
  fs.writeFileSync(out,JSON.stringify(qa,null,2)+'\n');
  await browser.close();
  console.log(qa.status);
})().catch(e=>{console.error('Private viewer QA FAILED:',e.stack||e);process.exit(1)});
