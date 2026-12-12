export const JAN_CLIPS={'Stand':'Stand / Idle','Walk':'Beverly_Shoreline_Walk'};
export async function loadCabinEditor({T,GLTFLoader,scene,outfit='original',character='jan'}){
 const yan=character==='yan', jess=character==='jess', name=yan?'Yan':jess?'Jess':'Jan';
 const src=new URL(yan?'./yan-travel.glb':jess?'./jess.glb?v=jess-cabin1':'./jan-r2-play.glb?v=jan-cabin1',import.meta.url);
 const gltf=await new GLTFLoader().loadAsync(src.href),model=gltf.scene;
 const root=new T.Group();root.name=jess?'Jess · approved swimwear':'Jan · R2 wildflower sundress';
 const box=new T.Box3().setFromObject(model,true),size=box.max.y-box.min.y,center=box.getCenter(new T.Vector3());
 if(!Number.isFinite(size)||size<1)throw new Error(name+' has invalid model bounds');
 const scale=1.70/size;model.scale.multiplyScalar(scale);
 model.position.set(-center.x*scale,-box.min.y*scale,-center.z*scale);
 const seen=new Set();
 if(outfit==='forest'||outfit==='evening')model.traverse(o=>{
  if(!o.isMesh)return;
  const palette=outfit==='forest'?{primary:[.62,1.13,.44],footwear:[.70,1.04,.66],accent:[.85,1.05,.68]}:{primary:[.79,.76,1.18],footwear:[.90,.77,1.15],accent:[.91,.78,1.14]};
  const region=jess?{'Bev approved swimwear opaque navy liner':'primary','Bev approved USA swimwear blue straps':'accent','Bev approved swimwear opaque red trim':'accent'}:{'Opaque cornflower-blue cotton':'primary','Navy canvas flat':'footwear','Muted blue toe stitch':'accent'};
  for(const material of [o.material].flat().filter(Boolean)){
   if(material.transparent||material.opacity<.999)continue;
   const weights=palette[region[material.name]];
   if(weights&&!seen.has(material)){
    seen.add(material);
    material.color.setRGB(...['r','g','b'].map((c,i)=>Math.min(1,material.color[c]*weights[i])));
   }
  }
 });
 root.add(model);scene.add(root);
 const mixer=new T.AnimationMixer(model),clips=new Map();
 for(const [action,name] of Object.entries(yan?{Stand:'Stand',Walk:'Walk',Run:'Run'}:JAN_CLIPS)){
  const clip=gltf.animations.find(a=>a.name===name);
  if(!clip)throw Error(name+' cabin motion is missing '+action);
  clips.set(action,mixer.clipAction(clip));
 }
 window.cabinPlayer={revision:jess?'Jess · Bev approved copy':'Jan R2',avatarLoaded:true,display:jess?'approved swimwear':'wildflower sundress',runtimeMotions:[...clips.keys()]};
 return {root,exact:true,eyeHeight:1.56,mixer,clips};
}
