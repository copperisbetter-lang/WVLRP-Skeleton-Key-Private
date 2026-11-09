# Zan — V2 Eye Layer Fix (2026-11-09)

Owner's Samsung screenshots of actual Zan V1 3D viewer show all-white eyes despite face/body rendering properly.

## Root cause confirmed in original model and viewer
- Authentic author DY_Gu_Eyes_01.jpg eye texture is present in V1 GLB and mapped to Pupils/Irises/Sclera geometry.
- Original native Genesis8 materials EyeMoisture and Cornea have glTF pbrMetallicRoughness.baseColorFactor[3] == 0 (fully transparent).
- Earlier custom standalone WebGL2 HTML viewer ignored alpha and rendered those overlays opaque using default image 0 (torso), physically covering real eye layers.
- Correction: Skip any primitive whose material baseColor alpha is below 0.001 in bespoke WebGL viewer; keep underlying original mesh and eye textures unchanged. VIEWER CODE ONLY; no vertex, face, body, joint or authored source material changes.

## Real local files
- ORIGINAL model: Zan_G8F_Authentic_Rigged_Model.glb, 7,571,624 bytes, SHA-256 29a881f3cbf28b68987748d8c791240611d8a1ec91eb879a1250b0aa81ad35d0. No model changes or new animation clips.
- UPDATED standalone viewer: Zan_G8F_Chrome_Viewer_V2_Eyes_Fixed.html, 10,108,763 bytes, SHA-256 ece7681ce0cfd6346fcb7c44b43a3c6a6c1afba6bf12c7bd78ed4c434caef670.
- Owner received new viewer file in conversation. Model's sandbox Chromium lacks WebGL2, so actual Android browser visual QA is PENDING. V1 original is preserved.
- Original 106.05MB source ZIP is still NOT uploaded to GitHub. Do not claim complete permanent source or viewer backup until actual bytes are in private repo or release.