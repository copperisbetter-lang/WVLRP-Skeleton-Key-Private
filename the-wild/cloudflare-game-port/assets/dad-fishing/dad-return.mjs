// Cecil's pack, walk and reading poses are runtime-only; the GLB stays untouched.
export const CAPTURE = 'dad-walk-home-v1';
export const CAMP_URL = '/camp/?arrival=dad-return&rev=reading1';
export const sat=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
export const smooth=(a,b,t)=>{const v=sat((t-a)/(b-a));return v*v*(3-2*v);};
export function makeRoute(T,points){
 const route=new T.CatmullRomCurve3(points.map(([x,z])=>new T.Vector3(x,0,z)),false,'centripetal');
 route.arcLengthDivisions=160;route.updateArcLengths();
 const length=route.getLength();
 const at=d=>route.getPointAt(sat(d/length));
 const yaw=d=>{const t=at(d+.10).sub(at(d-.10));return Math.atan2(t.x,t.z);};
 return {length,at,yaw};
}
export const landRoute=s=>[[s.x,s.z],[s.x-.11,s.z+1.73],[s.x-1.18,s.z+4.5],[13.6,84],[12.3,91],[10.2,98],[8.9,103.4]];
export const packEnd=12.4;
export const carrySpeed=1.19;
export function walkDistance(t,length,speed=carrySpeed){
 const span=length/speed+.72, edge=.72/span, u=sat(t/span), a=x=>x*x*x-.5*x**4;
 const v=u<edge?edge*a(u/edge):u>1-edge?1-edge-edge*a((1-u)/edge):u-edge*.5;
 return {d:length*sat(v/(1-edge)),span};
}
export function cecilMotion(T,model,anchor,ground,restInput){
 const all=[];model.traverse(o=>{if(o.isBone)all.push(o);});
 const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), up=vec(0,1,0), q=()=>new T.Quaternion();
 const bone=n=>model.getObjectByName('DAZ_G9_'+n),hip=bone('hip');
 const capture=()=>all.map(b=>[b.position.clone(),b.quaternion.clone(),b.scale.clone()]);
 const put=(p,b=p,u=0)=>p.forEach(([pos,rot,sc],i)=>{all[i].position.copy(pos).lerp(b[i][0],u);all[i].quaternion.copy(rot).slerp(b[i][1],u);all[i].scale.copy(sc).lerp(b[i][2],u);});
 const entered=capture(), sk=new Set();
 if(!restInput){model.traverse(n=>{if(n.isSkinnedMesh)sk.add(n.skeleton);}); for(const s of sk)s.pose();}
 const rest=restInput??capture();put(entered);
 const gp=b=>b.getWorldPosition(vec()), local=(x,y,z)=>anchor.localToWorld(vec(x,y,z));
 const wx=(b,rot)=>{b.quaternion.copy(b.parent.getWorldQuaternion(q()).invert().multiply(rot));b.updateWorldMatrix(false,true);};
 const aim=(b,c,target)=>{const p=gp(b),d=gp(c).sub(p),v=target.clone().sub(p);if(d.lengthSq()*v.lengthSq()>1e-12)wx(b,q().setFromUnitVectors(d.normalize(),v.normalize()).multiply(b.getWorldQuaternion(q())));};
 function solve(a,b,c,goal,pole,keep=false){
  const origin=gp(a),joint=gp(b),end=gp(c),u=goal.clone().sub(origin),l=origin.distanceTo(joint),m=end.distanceTo(joint);
  if(u.lengthSq()<1e-9)return;const d=sat(u.length(),Math.abs(l-m)+.002,l+m-.003);u.normalize();
  const side=pole.clone().addScaledVector(u,-pole.dot(u)).normalize(),e=(l*l-m*m+d*d)/(2*d);
  const middle=origin.clone().addScaledVector(u,e).addScaledVector(side,Math.sqrt(Math.max(0,l*l-e*e)));
  const before=keep?c.getWorldQuaternion(q()):null;
  aim(a,b,middle);aim(b,c,origin.addScaledVector(u,d));if(before)wx(c,before);
 }
 function base(x,z,yaw,pose=rest,y=ground(x,z),mix=0,to=pose){
  anchor.position.set(x,y,z);anchor.quaternion.setFromAxisAngle(up,yaw);put(pose,to,mix);anchor.updateMatrixWorld(true);
 }
 function shift(y,z=0){const p=gp(hip);p.y+=y;p.addScaledVector(forward(),z);hip.position.copy(hip.parent.worldToLocal(p));hip.updateWorldMatrix(false,true);}
 function turn(n,x,amount){const b=bone(n),d=x.clone().applyQuaternion(b.getWorldQuaternion(q()).invert());b.quaternion.multiply(q().setFromAxisAngle(d,amount));b.updateWorldMatrix(false,true);}
 function forward(){return vec(0,0,1).applyQuaternion(anchor.quaternion);}
 function side(){return vec(1,0,0).applyQuaternion(anchor.quaternion);}
 function hands(l,r){
  for(const [s,v,sign] of [['l',l,1],['r',r,-1]])if(v)solve(bone(s+'_upperarm'),bone(s+'_forearm'),bone(s+'_hand'),v,side().multiplyScalar(sign*.40).addScaledVector(forward(),-.78));
 }
 function feet(l,r){
  for(const [s,v] of [['l',l],['r',r]])solve(bone(s+'_thigh'),bone(s+'_shin'),bone(s+'_foot'),v,forward(),true);
 }
 function placeFeet(z=.14){const targets=[1,-1].map(s=>local(s*.117,0,z));for(const p of targets)p.y=ground(p.x,p.z)+.112;feet(...targets);}
 function walk(route,d,load=1){
  const p=route.at(d),yaw=route.yaw(d),stride=route.length/Math.max(1,Math.round(route.length/1.05));
  const wave=d/stride*Math.PI*2, w=smooth(0,.48,d)*(1-smooth(route.length-.49,route.length,d));
  base(p.x,p.z,yaw);shift(-.044+.017*Math.cos(wave*2-3.5)*w);
  turn('spine2',side(),.09);
  turn('spine3',up,.06*Math.sin(wave)*w);
  const step=(off,s)=>{
   const ph=d/stride+off,i=Math.floor(ph),u=ph-i,v=smooth(.63,1,u),mark=(i-off+.315+v)*stride;
   const p=route.at(mark), a=route.yaw(mark), neutral=local(s*.117,0,.02);
   p.x=T.MathUtils.lerp(neutral.x,p.x+Math.cos(a)*s*.117,w);
   p.z=T.MathUtils.lerp(neutral.z,p.z-Math.sin(a)*s*.117,w);
   p.y=ground(p.x,p.z)+.112+.060*Math.sin(Math.PI*v)**2*w;
   return p;
  };
  feet(step(0,1),step(.5,-1));
  const arm=.055*Math.cos(wave)*w;
  hands(local(.29,.85,.125-arm),local(-.30,.76,.047+arm*(1-.48*load)));
 }
 return {rest,capture,base,walk,shift,turn,hands,feet,placeFeet,local,side,forward,bone,gp};
}
export function makePack(T,scene){
 const mat=(color,roughness=.72)=>new T.MeshStandardMaterial({color,roughness});
 const fabric=mat(0x424638),black=mat(0x242122),wood=mat(0x876442),steel=mat(0x77786e,.4),caseMat=mat(0x635140),green=mat(0x34463a),netMat=new T.LineBasicMaterial({color:0x6c6254,transparent:true,opacity:.68});
 const shoulders=new T.Group(),tackle=new T.Group();
 scene.add(shoulders,tackle);shoulders.name='Two folded chairs, three rods and landing net';tackle.name='Tackle box and thermos';
 const box=(p,m,x,y,z,w,h,d)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(x,y,z);p.add(o);return o;};
 const tube=(p,m,r0,r1,a,b)=>{const v=new T.Vector3(...b).sub(new T.Vector3(...a)),o=new T.Mesh(new T.CylinderGeometry(r1,r0,v.length(),7),m);o.position.set(...a).addScaledVector(v,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize());p.add(o);return o;};
 const pieces={rods:new T.Group(),net:new T.Group(),chairs:new T.Group(),case:new T.Group(),thermos:new T.Group()};
 for(const k of ['rods','net','chairs'])shoulders.add(pieces[k]);
 for(const k of ['case','thermos'])tackle.add(pieces[k]);
 for(let i=0;i<3;i++){
  const x=i*.052-.06,z=.11+i*.025;
  const rod=new T.Group();pieces.rods.add(rod);
  tube(rod,wood,.013,.013,[x,-.57,z],[x,-.34,z]);
  tube(rod,black,.009,.003,[x,-.34,z],[x,1.16+i*.14,z]);
  tube(rod,steel,.025,.025,[x-.020,-.31,z+.017],[x+.021,-.31,z+.017]);
 }
 for(const z of [-.07,.04]){
  box(pieces.chairs,fabric,0,-.07,z,.40,.58,.047);
  for(const x of [-.21,.21])tube(pieces.chairs,steel,.012,.012,[x,-.49,z],[x,.29,z]);
  for(const y of [-.46,.27])tube(pieces.chairs,steel,.012,.012,[-.21,y,z],[.21,y,z]);
 }
 const net=pieces.net;net.position.set(-.25,.17,.055);
 tube(net,wood,.012,.011,[0,-.56,0],[0,.15,0]);
 const hoop=new T.Mesh(new T.TorusGeometry(.192,.011,7,28),steel);hoop.position.y=.31;hoop.scale.y=1.19;net.add(hoop);
 const pts=[];for(let i=0;i<13;i++){
  const a=i*Math.PI/6;pts.push(.19*Math.cos(a),.31+.225*Math.sin(a),0,0,.33,.15);
 }
 const geo=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(pts,3));net.add(new T.LineSegments(geo,netMat));
 box(pieces.case,caseMat,0,.073,0,.31,.14,.23);box(pieces.case,black,0,.151,0,.33,.027,.242);
 box(pieces.case,steel,0,.133,.126,.042,.028,.012);
 box(pieces.case,black,0,.204,0,.122,.018,.028);
 for(const x of [-.058,.058])box(pieces.case,black,x,.187,0,.018,.037,.028);
 tube(pieces.thermos,green,.04,.042,[.19,.006,0],[.19,.226,0]);
 tube(pieces.thermos,steel,.045,.045,[.19,.226,0],[.19,.257,0]);
 shoulders.visible=tackle.visible=false;
 return {shoulders,tackle,pieces};
}
export function carryPack(rig,pack){
 const l=rig.gp(rig.bone('l_hand')), r=rig.gp(rig.bone('r_hand'));
 const yaw=Math.atan2(rig.forward().x,rig.forward().z);
 pack.shoulders.position.copy(l).addScaledVector(rig.side(),.095).addScaledVector(rig.forward(),-.23);
 pack.shoulders.rotation.set(.08,yaw,.105,'YXZ');
 pack.tackle.position.copy(r);pack.tackle.position.y-=.205;pack.tackle.rotation.set(0,yaw,0);
}
