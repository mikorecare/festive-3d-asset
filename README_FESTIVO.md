# Festivo V1 — articulated mascot add-on

This is a separate procedural asset for the existing `festive-3d-asset` Python repository. It does not replace or import `main.py`, `products.py`, `reference_scene.py`, or `export_optimized.py`. The supplied front-view reference guides the design; the unseen back and side surfaces are approximated.

## Install / generate

Copy `main_festivo.py`, `export_festivo.py`, and the entire `mascot/` directory to the repository root. The optional reference image is in `mascot/reference/`. In Blender (target 4.5 LTS / 5.x), save your current work. Open `main_festivo.py` from disk in Scripting and press Alt+P. This creates a new scene called `FLP_Festivo_Studio` (with a numeric suffix on repeat runs), containing only the mascot. The existing house scene is not cleared. To see the character, select its objects and use Frame Selected (Numpad period); front view is Numpad 1, material preview is Z then M. To preview an animation in Blender, set `PREVIEW_CLIP = 'Walk'` in the script before running it, then play the timeline. Alternatively, use the Blender Python console, after generating:

```python
from mascot.scene import preview_clip
preview_clip(bpy.context.scene, 'ReferencePose')
```

Preview clips replace the previous generated preview keyframes only. The exported clips are authored independently of the current preview. The rig uses named transform pivots rather than a deforming skin/armature; upper arms, elbows, wrists, fingers, legs and eyes can be posed in the Outliner. The design has exactly 9 detached rays, golden-orange body, four navy thread ridges, white gloves with five articulated digits per hand, blue eyes, smile/teeth/tongue, and white/orange sneakers with FLP lettering on tongue and outer side. It is a stylized first-pass reconstruction, not a scanned or hand-sculpted replica. The neutral rest pose differs from the reference greeting; use `ReferencePose` for the greeting approximation.

## Separate GLB export

Open `export_festivo.py` from disk and press Alt+P, preferably in the Festivo scene. If no Festivo scene exists the script generates one. It exports the most recent generated scene if run from another scene, then restores the original scene. It writes:

```
output/festivo/Festivo_V1.glb
output/festivo/festivo_manifest.json
```

The exporter first creates a static Blender GLB (Z-up), validates the rest transforms, then embeds named glTF animation channels and a Y-up conversion root. This is deliberately separate from the house optimizer: the latter must not flatten the mascot's hierarchy. A failed transform check stops export instead of emitting incorrectly oriented motion. No imported lamps or cameras. Materials are plain PBR colors, not procedural Blender shaders. Copy the GLB to `public/models/Festivo_V1.glb` in Next.js. Its front faces +Z, ground is approximately Y=0; character is roughly 3.9 Blender units tall (scale the outer web group to suit your house).

## Animation API

| Name | Duration | Behavior |
|---|---:|---|
| Idle | 3.0s | gentle body sway |
| Walk | 1.1s | in-place walking cycle |
| Run | 0.72s | in-place running cycle |
| Jump | 1.15s | crouch, jump, land |
| Wave | 2.0s | right arm greeting |
| Talk | 2.4s | silent looping mouth motion |
| TalkGesture | 2.4s | alternating arm gestures |
| Blink | 0.22s | independent eye close/open |
| Grip_L / Grip_R | 0.45s | curl fingers and thumb |
| Release_L / Release_R | 0.45s | open fingers and thumb |
| Point_L / Point_R | 1.5s | point with one hand |
| Welcome | 2.0s | spread arms |
| Listen | 2.0s | body tilt and eyebrow motion |
| ReferencePose | 1.0s | approximate reference greeting pose |

Walk and Run are in-place: move a separate scene wrapper to travel. Talk and Blink affect disjoint controls and can run with locomotion. TalkGesture and Wave animate arm channels also used by locomotion, so avoid overlapping them without deliberate blending. Idle and locomotion share body channels. Grip/Release can be held at the end using `clampWhenFinished`; stop the previous grip/release action before starting its counterpart. Mouth motion is a stylized silent speech cycle, not audio, phoneme lip sync, or a speech synthesis service. Blink timing is randomized by the web app, not baked into every clip, so it can happen naturally during talking and other motions.

## Web example (Three.js / React Three Fiber)

No changes to the house or existing homepage are required. The following is an example component for the website, not a required dependency of the Python repo. It clones the GLB scene and uses an independent mixer. The example starts a walk or idle cycle and overlays talk plus randomized blinking. Place it inside your existing Canvas.

```tsx
'use client';
import { useGLTF } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';

export function Festivo({ motion = 'Idle', talking = false }: {
  motion?: 'Idle' | 'Walk' | 'Run' | 'Listen' | 'Jump' | 'Wave' | 'Welcome' | 'ReferencePose';
  talking?: boolean;
}) {
  const { scene, animations } = useGLTF('/models/Festivo_V1.glb');
  const model = useMemo(() => scene.clone(true), [scene]);
  const mixer = useMemo(() => new THREE.AnimationMixer(model), [model]);
  const blinkClock = useRef(2 + Math.random() * 3);
  const active = useRef<THREE.AnimationAction | null>(null);
  useEffect(() => {
    const clip = THREE.AnimationClip.findByName(animations, motion);
    if (!clip) return;
    const action = mixer.clipAction(clip);
    const once = ['Jump', 'Wave', 'Welcome'].includes(motion);
    action.reset().setEffectiveWeight(1).setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    action.clampWhenFinished = once;
    action.play();
    if (active.current && active.current !== action) active.current.stop();
    active.current = action;
  }, [motion, animations, mixer]);
  useEffect(() => {
    const clip = THREE.AnimationClip.findByName(animations, 'Talk');
    if (!clip) return;
    const action = mixer.clipAction(clip);
    if (talking) action.reset().setLoop(THREE.LoopRepeat, Infinity).play();
    else action.stop();
    return () => { action.stop(); };
  }, [talking, animations, mixer]);
  useFrame((_, dt) => {
    blinkClock.current -= dt;
    if (blinkClock.current <= 0) {
      const clip = THREE.AnimationClip.findByName(animations, 'Blink');
      if (clip) {
        const blink = mixer.clipAction(clip);
        blink.reset().setLoop(THREE.LoopOnce, 1);
        blink.clampWhenFinished = false;
        blink.play();
      }
      blinkClock.current = 2 + Math.random() * 4;
    }
    mixer.update(Math.min(dt, 0.1));
  });
  useEffect(() => () => {
    mixer.stopAllAction();
    mixer.uncacheRoot(model);
  }, [mixer, model]);
  return <primitive object={model} />;
}
```

Example usage: `<group position={[2,0,3]} scale={0.45}><Festivo motion="Walk" talking /></group>`. Render continuously while animation plays, or call invalidate when using a demand-rendered canvas. To make him actually move through the scene, animate the outer group position independently from the in-place walk cycle. Individual controls can also be accessed by exact node name, e.g. `Festivo_Wrist_R`, or `userData.festivo_control`. Do not directly pose a control while a clip is actively writing the same channel.

## Validation / limitations

The add-on is designed for Blender 4.5/5.x but this delivery was not executed inside Blender: the environment lacks the Blender executable and `bpy`. Python syntax and the standalone GLB animation writer are checked with the included synthetic fixture test. Run the generator, preview `ReferencePose`, export, then inspect `gltf.animations` in Three.js and verify the model visually. It uses a rigid articulated hierarchy with overlapping joints; smooth skinned bending, anatomically precise glove deformation, full lip sync, exact reference likeness, and production-grade foot contact are not claimed. The reference is only one view. No actual rendered character or GLB is supplied here; the scripts generate them locally. If the Blender exporter changes local axes or drops empty pivots, the rest-transform validation reports the failure. Existing FLP house assets remain untouched.
