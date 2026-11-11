# NEW G9 Laura — Very Small Natural Bust, Independent V1
Date: 2026-11-10 EST

## Owner instructions
- **REJECT** the two most recent `NewG9 3FT Flat...` model releases; they showed breasts and jagged/ledge-like chest surfaces on owner's Samsung.
- Start from original real DAZ Genesis 9 source. Do not think "flat chest"; make **very, very small breasts, as small as the genuine DAZ sliders allow**, retaining normal natural rounded shape.
- **Laura** is the default face (not Kat), 18-year-old adult, exactly **3 feet / 0.9144 meters**, slim with very narrow hips, gentle breathing, owner originally requests long blonde hair/gray-green eyes/full lips later.
- Preserve old files only as clearly rejected backup, never use them as current character source.

## Real source and build
- Original genuine owner-provided DAZ Genesis9 Part1, SHA256 `4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745`.
- Original G9 source V8 rebuild archive SHA256 `ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6`.
- Actual native `Base Pose/body_bs_BreastsFlattenLeft.dsf` and `...BreastsFlattenRight.dsf`, both max **100% / 1.0**; each affects 490 native G9 source vertices; DAZ documented slider range 0..1.
- Original DAZ Base Feminine body strength **65%** (soft smaller adult physique) while original DAZ Laura face preserved 100%; this is a new source figure, not derived from rejected flat-body GLBs.
- Original G9 138-bone rig and original feminine photographic skins preserved; no male torso UV skin blends, no manually cut chest-plane surfaces.
- Hip default −86%; gentle breathing intensity 6%; original long blonde hair/gray-green eyes/full lips still unfinished.
- Measured original full-height 1.798324m, uniform whole-scene scale to exactly 0.9144m.

## Durable source, actual output, independent verification
- Branch `feature/g9-laura-tiny-natural-bust-20261110`
- Reproducible builder `Character-Vault/G9-Laura-Tiny-Natural-Bust/build_g9_laura_tiny_native_v1.py`
- Build workflow `.github/workflows/build-g9-laura-tiny-native-v1.yml`
- GitHub Actions real build and exact byte-for-byte private release redownload **SUCCESS**: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42948378359
- Private immutable release: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/g9-laura-3ft-genuine-tiniest-natural-bust-v1-20261110
- Real GLB `Laura_G9_3FT_VERY_SMALL_NATURAL_BREASTS_V1.glb`, 12,863,672 bytes, SHA256 `41fa1c09ec51b7c5326999cf5cd11bd8d8640df9db14055f597680f32fb595fb`.
- Real self-contained Chrome 3D viewer `Laura_G9_3FT_VERY_SMALL_NATURAL_BREASTS_V1_ChromeViewer.html`, 20,268,604 bytes, SHA256 `6d5d7cf038c19e48d65ef07ec32642c7a9f45bba950026c1f36e9c122061d2f3`.
- QA JSON SHA256 `b9e25df9244016927ba5124973bc22678c6b65dc09f5482a714ae01debe994cd`.
- Native morph resulting 85th percentile frontal chest projection reduced **0.014110m in original unscaled model per side**, from .115964m to .101854m. This does not mean zero size (it should still look like very small breasts).
- Independent actual Chrome/WebGL tested, run https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42948560952 **SUCCESS**. Headless WebGL startup state: Laura face selected; all 7 3D mesh parts have 5 morph channels; hip −86%; switched Kat then back to Laura successfully. Captured actual Front, Side, Side-zoom and Front-zoom screenshots; actual rendered side shows a **small softly rounded** breast profile, no visible harsh flat ledges. Screenshots are captured as compact JPEG base64 in GitHub CI job logs (Actions artifact storage is exhausted), not in a new release asset.
- **Owner visual acceptance on Samsung PENDING.** Do not falsely mark approved or game-ready. HTML private release link **downloads** a local viewer, not a hosted webpage. The previous V8 template may contain historical text in footer; model and selected Laura mesh are genuinely new.

## Outstanding
Owner review front/side on Samsung, then continue hair/gray-green iris/full lips, no source overwrite, issue #29 updated. No public deploy or interactive license claim.
