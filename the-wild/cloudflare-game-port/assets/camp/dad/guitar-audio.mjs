// Local CC0 guitar recording, started only after a player gesture.
export function guitarAudio(){
 let audio=null,master=null,clip=null,source=null,loading=false,muted=false,ended=false;
 let firstAge=0,when=0;
 async function arm(){
  try{
   if(!audio){
    const API=globalThis.AudioContext??globalThis.webkitAudioContext;if(!API)return;
    audio=new API();master=audio.createGain();master.gain.value=.84;master.connect(audio.destination);
   }
   if(audio.state==='suspended')await audio.resume();
   if(loading||clip)return;
   loading=true;
   const r=await fetch(new URL('./spanish-romance.ogg',import.meta.url));if(!r.ok)throw new Error('Missing guitar audio');
   clip=await audio.decodeAudioData(await r.arrayBuffer());
  }catch{}finally{loading=false;}
 }
 function stop(){if(source){try{source.stop();}catch{} source=null;}}
 function sync(playing,age){
  if(!playing){stop();ended=false;return;}
  if(muted||ended||!clip||!audio||audio.state!=='running'||source||age>=clip.duration-.03)return;
  const s=audio.createBufferSource();source=s;s.buffer=clip;s.connect(master);
  when=audio.currentTime;firstAge=age;
  s.onended=()=>{if(source===s){source=null;ended=true;}};
  s.start(when,age);
 }
 function playhead(){return source&&audio.state==='running'?firstAge+audio.currentTime-when:null;}
 return {arm,sync,playhead,toggle(){muted=!muted;if(muted)stop();else void arm();return muted;}};
}
