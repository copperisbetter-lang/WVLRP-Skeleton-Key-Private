const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const ramp=(v)=>{const x=clamp(v);return x*x*(3-2*x);};
const smooth=(a,b,t)=>ramp((t-a)/(b-a));
const rad=Math.PI/180;
// Additive visitor look layered after the authored mixer. It never interrupts
// a walk, sand play, or a resting pose, and returns to the exact prior motion.
export function visitorGreeting({T, model, kind, phase=0, maxTurn=72, near=5.0}){
 const head=model.getObjectByName('head'), neck=model.getObjectByName('neck_01');
 if(!head?.parent)throw Error('Visitor greeting needs a head bone');
 const mh=new T.Quaternion(), rh=new T.Quaternion();
 model.updateMatrixWorld(true);model.getWorldQuaternion(mh);head.getWorldQuaternion(rh);
 const localForward=new T.Vector3(0,0,1).applyQuaternion(mh).applyQuaternion(rh.invert());
 const boneQ=new T.Quaternion(), rot=new T.Quaternion(), desired=new T.Quaternion(), eased=new T.Quaternion(),
       baseHead=new T.Quaternion(), baseNeck=new T.Quaternion(), neckStep=new T.Quaternion();
 const hp=new T.Vector3(), target=new T.Vector3(), front=new T.Vector3(), axis=new T.Vector3(), right=new T.Vector3(), ownAxis=new T.Vector3();
 const upper=new T.Vector3(0,1,0);
 const smiles=[],lids=[], touched=[];
 model.traverse(o=>{
  const d=o.morphTargetDictionary;
  if(!d||!o.morphTargetInfluences)return;
  const si=d['Visitor smile']??d['Laughter smile'];
  if(si!==undefined)smiles.push([o,si,d['Visitor smile']!==undefined?.64:.43]);
  for(const label of ['Eyes closed','Closed-eye clearance'])if(d[label]!==undefined)lids.push([o,d[label]]);
 });
 if(kind==='smile'&&!smiles.length)throw Error('Visitor greeting needs a smile shape');
 const state={visits:0,mode:'idle',smile:0,nod:0,turned:0,side:0};
 let elapsed=0,start=-999,next=0,encounter=0,active=false,armed=true,applied=false;
 function restore(){
  if(!applied)return;
  head.quaternion.copy(baseHead);
  if(neck)neck.quaternion.copy(baseNeck);
  for(const [o,i,value] of touched)o.morphTargetInfluences[i]=value;
  touched.length=0;applied=false;
 }
 function set(o,i,value){touched.push([o,i,o.morphTargetInfluences[i]]);o.morphTargetInfluences[i]=value;}
 function multiplyWorld(bone,q){
  bone.getWorldQuaternion(boneQ);
  bone.quaternion.multiply(rot.copy(boneQ).invert().multiply(q).multiply(boneQ));
  bone.updateWorldMatrix(false,false);
 }
 function update(dt,visitor){
  dt=Math.max(0,Math.min(.12,dt));elapsed+=dt;
  head.getWorldPosition(hp);
  const valid=visitor&&Number.isFinite(visitor.x)&&Number.isFinite(visitor.y)&&Number.isFinite(visitor.z);
  if(valid)target.set(visitor.x,visitor.y,visitor.z).sub(hp);
  const dist=valid?target.length():Infinity,vert=valid?Math.abs(target.y):Infinity;
  const inRange=dist>=.36&&dist<=near&&vert<2.15;
  if(!inRange){encounter=0;if(dist>near+.75)armed=true;}
  if(inRange&&armed){encounter+=dt;if(elapsed>=next&&encounter>=.20+phase){start=elapsed;active=true;armed=false;eased.identity();state.visits++;}}
  const t=elapsed-start;
  if(active&&(t>=2.35||dist>near+1.1)){active=false;next=elapsed+3.4+phase;state.mode='idle';}
  if(!active&&inRange&&elapsed>next+6.3+phase)armed=true;
  state.mode=active?'greeting':'idle';
  state.smile=0;state.nod=0;state.turned=0;state.side=0;
  if(!active||!valid||dist<.2)return;
  const blend=smooth(0,.54,t)*(1-smooth(1.38,2.35,t));
  const facial=smooth(.32,.69,t)*(1-smooth(1.24,1.95,t));
  const dip=kind==='nod'?smooth(.62,.84,t)*(1-smooth(.87,1.16,t))*.145:0;
  if(blend<.0001&&facial<.0001&&dip<.0001)return;
  head.getWorldQuaternion(mh);
  front.copy(localForward).applyQuaternion(mh).normalize();
  target.normalize();
  desired.setFromUnitVectors(front,target);
  const a=2*Math.acos(Math.min(1,Math.abs(desired.w)));
  const cap=Math.min(1,maxTurn*rad/Math.max(a,.0001));
  // Blend positional changes while the head follows an orbiting/approaching visitor.
  eased.slerp(desired,1-Math.exp(-17*dt));
  const amount=cap*blend;
  baseHead.copy(head.quaternion);if(neck)baseNeck.copy(neck.quaternion);applied=true;
  if(neck){
   neckStep.identity().slerp(eased,amount*.22);
   multiplyWorld(neck,neckStep);
  }
  ownAxis.copy(front).cross(target);
  state.side=Math.sign(ownAxis.y);
  desired.identity().slerp(eased,amount*(neck?.78:1));
  multiplyWorld(head,desired);
  if(dip){
   front.copy(localForward).applyQuaternion(head.getWorldQuaternion(mh));
   right.copy(upper).cross(front).normalize();
   if(right.lengthSq()>.99)multiplyWorld(head,desired.setFromAxisAngle(right,dip));
  }
  for(const [o,i,strength] of smiles)if(kind==='smile')set(o,i,Math.max(o.morphTargetInfluences[i],strength*facial));
  for(const [o,i] of lids)set(o,i,o.morphTargetInfluences[i]*(1-facial*.90));
  state.smile=kind==='smile'?facial*smiles[0][2]:0;state.nod=dip;state.turned=a*amount;
 }
 return {restore,update,state};
}
