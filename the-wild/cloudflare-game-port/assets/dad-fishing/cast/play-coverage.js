// Apply the fit to the existing garment in memory. The exported model, UVs,
// indices and weights stay intact, and no separate garment is drawn.
export function fitOriginalSwimBottom({T,model}) {
 const bottom=model.getObjectByName('Bikini_bottom');
 if(!bottom?.isSkinnedMesh)throw new Error('Original swim bottom was not found');
 const garment=bottom.geometry.clone();
 const p=garment.getAttribute('position');
 for(let i=0;i<p.count;i++){
  const x=Math.abs(p.getX(i)), y=p.getY(i);
  const center=1-T.MathUtils.smoothstep(x,.009,.030);
  const bridge=1-T.MathUtils.smoothstep(y,.600,.623);
  if(center*bridge>0)p.setY(i,y-.001*center*bridge);
 }
 p.needsUpdate=true;
 garment.computeVertexNormals();
 garment.computeBoundingBox();
 garment.computeBoundingSphere();
 bottom.geometry=garment;
 const body=model.getObjectByName('Young_AdventurerBody');
 if(!body?.material||!bottom.material?.color)throw new Error('Could not install the opaque seam lining');
 // A runtime fabric-colored lining, limited to the seam. The visible
 // original piece stays on top; there is no separate pair of shorts.
 const lining=body.material.clone();
 const plum=bottom.material.color.clone();
 lining.customProgramCacheKey=()=> 'opaque-swim-seam-v2';
 lining.onBeforeCompile=shader=>{
  shader.uniforms.seamLiningColor={value:plum};
  shader.vertexShader='varying vec2 vSeamFit;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSeamFit=position.xy;');
  shader.fragmentShader='varying vec2 vSeamFit;\nuniform vec3 seamLiningColor;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float width=mix(0.027,0.047,smoothstep(0.577,0.649,vSeamFit.y));
   if(vSeamFit.y>=0.562 && vSeamFit.y<=0.696 && abs(vSeamFit.x)<=width)
     diffuseColor=vec4(seamLiningColor,1.0);
  `);
 };
 body.material=lining;
 return bottom;
}
