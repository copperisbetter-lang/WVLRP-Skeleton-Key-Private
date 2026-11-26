// Isolated V14 celestial clock foundation; not installed in the viewer.
// North = -Z, east = +X, up = +Y. Charleston-area coordinates are provisional.
// Astronomy Engine 2.1.19 API: https://github.com/cosinekitty/astronomy
export const config = {
  "start": "2026-11-26T04:00:00.000Z",
  "zone": "America/New_York",
  "latitude": 38.35,
  "longitude": -81.63,
  "realHoursPerDay": 8
};
export function createClock(start,realHoursPerDay=8) {
 let ms=Date.parse(start),rate=24/realHoursPerDay;
 if(!Number.isFinite(ms)||!Number.isFinite(rate)||rate<=0)throw Error("Invalid clock configuration");
 return {date:()=>new Date(ms),advance(seconds){if(!Number.isFinite(seconds)||seconds<0)throw Error("Invalid elapsed time");ms+=seconds*1000*rate;return new Date(ms);},setDate(iso){const n=Date.parse(iso);if(!Number.isFinite(n))throw Error("Invalid date");ms=n;},setDayLength(hours){if(!Number.isFinite(hours)||hours<=0)throw Error("Invalid day length");rate=24/hours;}};
}
export function skyDirection(azimuth,altitude){
 const a=azimuth*Math.PI/180,h=altitude*Math.PI/180;
 return [Math.sin(a)*Math.cos(h),Math.sin(h),-Math.cos(a)*Math.cos(h)];
}
export function celestialState(A,date,latitude,longitude){
 const observer=new A.Observer(latitude,longitude,0);
 function body(b){const e=A.Equator(b,date,observer,true,true);const h=A.Horizon(date,observer,e.ra,e.dec,"normal");return {altitude:h.altitude,azimuth:h.azimuth,direction:skyDirection(h.azimuth,h.altitude)};}
 const sun=body(A.Body.Sun),moon=body(A.Body.Moon);
 const t=Math.max(0,Math.min(1,(sun.altitude+12)/18));
 return {date:date.toISOString(),sun,moon,daylight:t*t*(3-2*t),moonPhaseDegrees:A.MoonPhase(date),starRotation:A.Rotation_EQJ_HOR(date,observer)};
}
