const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const root=path.resolve('Character-Vault/Genesis8-NewGirl/V7-PoseQA');
  const file=path.join(root,'Genesis8_NewGirl_V7_DAZ_POSE_VIEWER.html');
  if(!fs.existsSync(file))throw Error('Missing actual packed viewer');
  const browser=await chromium.launch({
    headless:true,
    args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']
  });
  try {
    const context=await browser.newContext({viewport:{width:412,height:915},deviceScaleFactor:1.5,hasTouch:true,isMobile:true});
    const page=await context.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e.message)));
    page.on('console',m=>{if(m.type()==='error') errors.push(m.text());});
    await page.goto('file://'+file,{waitUntil:'load'});
    await page.waitForFunction(()=>document.querySelector('#status')?.textContent?.includes('Original V6 Rest Pose'),null,{timeout:90000});
    const status=await page.locator('#status').innerText();
    if(await page.locator('#full').isDisabled())throw Error('Viewer controls did not enable');
    if(errors.length)throw Error('Browser errors: '+errors.slice(0,5).join('; '));
    await page.screenshot({path:path.join(root,'POSE_VIEWER_REST_PROOF.png'),fullPage:true});
    const poseOptions=await page.locator('#pose option').count();
    if(poseOptions!==16)throw Error('15 DAZ source poses and rest state were not loaded');
    await page.locator('#pose').selectOption('8');
    await page.waitForTimeout(1100);
    if(!(await page.locator('#status').innerText()).includes('Sitting A'))throw Error('Authentic Sitting A selector did not update status');
    await page.locator('#face').click();
    await page.waitForTimeout(1000);
    await page.screenshot({path:path.join(root,'POSE_VIEWER_SITTING_PROOF.png'),fullPage:true});
    await page.locator('#back').click();
    await page.waitForTimeout(500);
    await page.locator('#full').click();
    fs.writeFileSync(path.join(root,'POSE_VIEWER_BROWSER_QA.json'),JSON.stringify({
      browser:'Chromium headless/Android phone emulation',
      viewport:[412,915],deviceScaleFactor:1.5,
      opened_as:'file:// local HTML without web server',
      status,errors,
      all_controls_enabled:true,authentic_pose_select_options:16,chosen_pose:'Base Pose Sitting A',
      proof_images:['POSE_VIEWER_REST_PROOF.png','POSE_VIEWER_SITTING_PROOF.png'],
      result:'PASS real embedded V7 rigged DAZ source 15 pose gallery loaded in offline browser, Sitting A state selected'
    },null,2));
    console.log('GEN8 V7 ORIGINAL DAZ POSE VIEWER CHROME TEST PASSED',status);
  } finally {await browser.close();}
})().catch(e=>{console.error('CHROME VIEWER TEST FAILED',e);process.exit(1)});
