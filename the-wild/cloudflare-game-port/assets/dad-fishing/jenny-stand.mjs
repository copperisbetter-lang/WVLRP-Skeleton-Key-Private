export const STAND={x:-3.42,z:95.2,yaw:Math.PI};
export const SEAT={offset:-.075,scale:1.14,height:.310};
export const RANGE={enter:3.25,exit:6.2,load:27};
export function standLocation(physics){
 const y=physics.ground(STAND.x,STAND.z);
 if(!Number.isFinite(y)||y<.36||physics.rocks.some(r=>Math.hypot(STAND.x-r.x,STAND.z-r.z)<r.r+2.5))throw Error('Lemonade stand clearance');
 return {...STAND,y};
}
export function approachPoint(stand){return {x:stand.x+1.65,z:stand.z-2.38};}
export function standBlocks(stand,x,z){return (Math.abs(x-stand.x)<.70&&Math.abs(z-(stand.z-.57))<.36)||((x-stand.x)/.38)**2+((z-(stand.z-SEAT.offset-.10))/.39)**2<1;}
export function approachGreetingGate(){
 let inside=false,used=false;
 return {
  update(p,s){
   const d=p&&p.mode==='walk'?Math.hypot(p.x-s.x,p.z-(s.z-.57)):Infinity;
   if(d>RANGE.exit){used=false;inside=false;}
   else if(d<RANGE.enter&&p.z<s.z+.55)inside=true;
   else if(!used)inside=false;
   return {d,inside,canStart:inside&&!used};
  },
  markPlayed(){used=true;}, reset(){inside=false;used=false;}
 };
}
export function addJennyStand({T,scene,physics,loader}){
 const s=standLocation(physics);
 const root=new T.Group();root.name='Jenny’s lemonade stand';root.position.set(s.x,s.y,s.z);root.rotation.y=s.yaw;scene.add(root);
 const material=(color,roughness=.88)=>new T.MeshStandardMaterial({color,roughness});
 const cedar=material(0x9a6032),edge=material(0xb17b45),sage=material(0x506641);
 const pottery=material(0x7ea6a6,.42),yellow=material(0xe3b523,.61),paper=material(0xffefcf);
 const add=(g,m,x,y,z)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);root.add(o);return o;};
 const box=(x,y,z,w,h,d,m)=>add(new T.BoxGeometry(w,h,d),m,x,y,z);
 const cylinder=(x,y,z,rt,rb,h,m)=>add(new T.CylinderGeometry(rt,rb,h,12),m,x,y,z);
 for(const x of [-.47,.47])for(const z of [.40,.74]){
  const ground=physics.ground(s.x-x,s.z-z);
  const foot=Math.min(-.02,(ground??s.y)-s.y-.012),top=.665;
  box(x,(top+foot)/2,z,.064,top-foot,.065,cedar);
 }
 for(let k=0;k<5;k++)box(0,.686,.37+k*.108,1.12,.037,.105,k%2?cedar:edge);
 box(0,.575,.794,1.08,.176,.038,sage);box(0,.254,.727,1.03,.043,.05,cedar);
 const can=document.createElement('canvas');can.width=512;can.height=100;
 const ctx=can.getContext('2d');ctx.fillStyle='#4b6444';ctx.fillRect(0,0,512,100);ctx.strokeStyle='#c8ae71';ctx.lineWidth=4;ctx.strokeRect(9,8,494,84);ctx.font='bold 40px Georgia, serif';ctx.fillStyle='#fff0bb';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('FRESH LEMONADE',256,51);
 const tex=new T.CanvasTexture(can);tex.colorSpace=T.SRGBColorSpace;
 add(new T.PlaneGeometry(1.015,.171),new T.MeshStandardMaterial({map:tex,roughness:.93}),0,.575,.814);
 cylinder(-.365,.803,.56,.063,.071,.196,pottery);cylinder(-.365,.907,.56,.054,.052,.027,pottery);
 const handle=add(new T.TorusGeometry(.047,.008,6,16),pottery,-.443,.830,.56);handle.rotation.y=0;
 add(new T.SphereGeometry(.034,10,7),pottery,-.305,.902,.56).scale.set(1,.33,.69);
 for(const x of [.28,.38])cylinder(x,.743,.63,.029,.021,.074,paper);
 add(new T.SphereGeometry(.034,10,7),yellow,-.19,.734,.69).scale.set(1,.76,.72);
 add(new T.SphereGeometry(.027,10,7),yellow,-.14,.73,.62).scale.set(1,.83,.73);
 const btn=document.createElement('button');btn.type='button';btn.textContent='Hear Jenny';btn.hidden=true;btn.className='jenny-hear';document.body.append(btn);
 const subtitle=document.createElement('div');subtitle.className='jenny-subtitle';subtitle.hidden=true;document.body.append(subtitle);
 const asset=(name)=>new URL('./jenny/'+name,import.meta.url).href;
 const audio=new Audio(asset('greeting.mp3'));audio.preload='none';
 const gate=approachGreetingGate();let mix,action,clip,avatar,state='loading',loadStarted=false,words=[],token=0,lastText='',busy=false,lastInside=false,failed=false;
 const debug={model:false,speech:'idle',starts:0,error:null,audioTime:0};
 fetch(asset('cues.json')).then(r=>r.ok?r.json():null).then(c=>{words=c?.dialogue??[];}).catch(()=>{});
 function load(){
  if(loadStarted)return;loadStarted=true;audio.preload='metadata';
  loader.load(asset('jenny-stool-r163.glb'),g=>{
   clip=g.animations.find(a=>a.name==='Jenny - Stand approach greeting');
   if(!clip){debug.error='Greeting animation missing';failed=true;return;}
   avatar=g.scene;
   const z=s.z-SEAT.offset, at=(x,z)=>physics.ground(x,z)??s.y;
   const origin=at(s.x,z);
   const pitch=Math.atan2(at(s.x,z-.48)-origin,.48);
   const roll=Math.atan2(at(s.x-.20,z)-at(s.x+.20,z),.40);
   const seat=new T.Group();seat.name='Jenny seated on her stool';
   seat.position.set(0,origin-s.y+.003,SEAT.offset);
   seat.rotation.set(-pitch,0,roll);
   seat.add(avatar);avatar.scale.setScalar(SEAT.scale);root.add(seat);
   const attach=(geometry,mat,x,y,z)=>{
    const mesh=new T.Mesh(geometry,mat);mesh.position.set(x,y,z);seat.add(mesh);return mesh;
   };
   const seatWood=material(0xa16b3a), legWood=material(0x81502b);
   const top=attach(new T.CylinderGeometry(.177,.173,.049,24),seatWood,0,SEAT.height-.0245,-.031);
   top.name='Round cedar stool seat';
   for(let i=0;i<4;i++){
    const a=Math.PI*.25+i*Math.PI*.5;
    const c=Math.cos(a),sn=Math.sin(a),z0=-.031;
    const bottom=new T.Vector3(c*.153,0,z0+sn*.153),upper=new T.Vector3(c*.116,.275,z0+sn*.116);
    const axis=upper.clone().sub(bottom);
    const leg=attach(new T.CylinderGeometry(.020,.018,axis.length(),9),legWood,0,0,0);
    leg.position.copy(bottom).addScaledVector(axis,.5);
    leg.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize());
   }
   attach(new T.BoxGeometry(.225,.026,.028),legWood,0,.12,-.031);
   attach(new T.BoxGeometry(.028,.026,.225),legWood,0,.12,-.031);
   // An inexpensive soft contact shadow anchors both her feet and the hem.
   const shadowCanvas=document.createElement('canvas');shadowCanvas.width=64;shadowCanvas.height=64;
   const sh=shadowCanvas.getContext('2d'),g0=sh.createRadialGradient(32,32,3,32,32,31);
   g0.addColorStop(0,'rgba(25,18,10,.28)');g0.addColorStop(.6,'rgba(25,18,10,.17)');g0.addColorStop(1,'rgba(25,18,10,0)');sh.fillStyle=g0;sh.fillRect(0,0,64,64);
   const shadowTex=new T.CanvasTexture(shadowCanvas);
   const shadow=new T.Mesh(new T.PlaneGeometry(.56,.66),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1}));
   shadow.rotation.x=-Math.PI/2;shadow.position.set(0,.003,.10);seat.add(shadow);
   mix=new T.AnimationMixer(avatar);action=mix.clipAction(clip);action.setLoop(T.LoopOnce,1);action.clampWhenFinished=true;
   debug.model=true;state='idle';still();
  },undefined,err=>{failed=true;debug.error=String(err?.message??err);console.warn('Jenny could not load',err);});
 }
 function still(){
  if(!action)return;
  action.reset().play();action.time=Math.max(0,clip.duration-.035);mix.update(0);
 }
 function caption(text){
  if(text===lastText)return;lastText=text;subtitle.textContent=text;subtitle.hidden=!text;
 }
 function cancel(){
  token++;busy=false;audio.pause();if(audio.readyState>0)audio.currentTime=0;
  state=action?'idle':'loading';debug.speech='idle';btn.hidden=true;caption('');still();
 }
 function begin(){
  if(!action||busy||state==='playing'||!lastInside)return;
  const run=++token;busy=true;btn.hidden=true;
  if(audio.readyState>0)audio.currentTime=0;
  Promise.resolve(audio.play()).then(()=>{
   if(run!==token||!lastInside)return;
   busy=false;state='playing';gate.markPlayed();debug.speech='playing';debug.starts++;
   action.reset().play();
  }).catch(()=>{
   if(run!==token)return;
   busy=false;state='tap';debug.speech='tap';btn.hidden=!lastInside;
  });
 }
 btn.addEventListener('click',begin);
 audio.addEventListener('ended',()=>{state='idle';debug.speech='finished';caption('');still();});
 function step(player,camera){
  const r=gate.update(player,s);lastInside=r.inside;
  const dist=Math.min(r.d,camera?Math.hypot(camera.x-s.x,camera.z-s.z):Infinity);
  if(dist<RANGE.load)load();
  if(!action||failed)return;
  if((r.d>RANGE.exit&&(busy||state==='playing'||state==='tap'))||(busy&&!r.inside)){cancel();return;}
  if(r.canStart&&state==='idle')begin();
  if(state==='tap')btn.hidden=!r.inside;
  if(state!=='playing')return;
  const t=audio.currentTime;debug.audioTime=t;
  if(action.paused||!action.enabled)action.reset().play();
  action.time=Math.min(t,clip.duration-.001);mix.update(0);
  audio.volume=Math.max(.12,Math.min(1,1-(r.d-2.3)*.21));
  const k=words.findLastIndex(c=>t>=c.at);
  caption(k<0?'':words[k].line);
 }
 return {step,blocks:(x,z)=>standBlocks(s,x,z),placement:s,approach:approachPoint(s),debug,root};
}
