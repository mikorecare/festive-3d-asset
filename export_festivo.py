"""Separate Festivo GLB exporter. Does not invoke the house exporter."""
import sys,json,tempfile,importlib,inspect
from pathlib import Path
import bpy

def script_dir():
    if '__file__' in globals() and Path(__file__).is_file(): return Path(__file__).resolve().parent
    text=getattr(bpy.context.space_data,'text',None)
    if text and text.filepath: return Path(bpy.path.abspath(text.filepath)).resolve().parent
    raise RuntimeError('Open export_festivo.py from disk before running.')
ROOT=script_dir()
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from mascot.scene import build_scene,get_controls,get_rest
# Reload from disk on every run, even in an existing Blender session.
import mascot.glb_clips as clips_module
importlib.invalidate_caches()
# Remove stale bytecode so an overwritten file cannot reuse old code.
cached = getattr(clips_module, '__cached__', None)
if cached:
    Path(cached).unlink(missing_ok=True)
clips_module = importlib.reload(clips_module)
expected = (ROOT / 'mascot' / 'glb_clips.py').resolve()
if Path(clips_module.__file__).resolve() != expected:
    raise RuntimeError(f'Wrong mascot package loaded: {clips_module.__file__}. Restart Blender and open the exporter from {ROOT}')
append_clips = clips_module.append_clips
if 'Duplicate character node name: ' in append_clips.__code__.co_consts:
    raise RuntimeError('Old glb_clips.py loaded. Replace it with the corrected file at '+str(expected))
print('Festivo exporter: loaded corrected animation module from', expected)

OUTPUT_DIR=ROOT/'output'/'festivo'
OUTPUT_NAME='Festivo_V1.glb'

def export():
    original_scene=bpy.context.scene
    scene=original_scene if original_scene.get('festivo_scene') else next((s for s in reversed(list(bpy.data.scenes)) if s.get('festivo_scene')),None)
    if scene is None: scene,_,_=build_scene()
    bpy.context.window.scene=scene
    controls=get_controls(scene); rest=get_rest(controls)
    # Preserve any current Blender animation preview while exporting the neutral rig.
    frame=scene.frame_current
    saved={n:(o.location.copy(),o.rotation_euler.copy(),o.scale.copy(),o.animation_data.action if o.animation_data else None, o.animation_data.use_nla if o.animation_data else None) for n,o in controls.items()}
    OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
    try:
        for n,o in controls.items():
            if o.animation_data: o.animation_data.action=None; o.animation_data.use_nla=False
            o.location=rest[n]['translation']; o.rotation_euler=rest[n]['rotation']; o.scale=rest[n]['scale']
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        root=controls['Root']
        for o in [root,*root.children_recursive]: o.select_set(True)
        bpy.context.view_layer.objects.active=root
        with tempfile.TemporaryDirectory() as tmp:
            static=Path(tmp)/'festivo_static.glb'
            bpy.ops.export_scene.gltf(filepath=str(static),export_format='GLB',use_selection=True,export_yup=False,export_animations=False,export_extras=True,export_cameras=False,export_lights=False)
            manifest=append_clips(static,OUTPUT_DIR/OUTPUT_NAME,rest)
        (OUTPUT_DIR/'festivo_manifest.json').write_text(json.dumps({'asset':OUTPUT_NAME,'ray_count':9,'up':'+Y','front':'+Z','units':'meters','clips':manifest,'controls':['Festivo_'+n for n in rest]},indent=2),encoding='utf-8')
        print('Exported',OUTPUT_DIR/OUTPUT_NAME,'with',len(manifest),'animation clips')
    finally:
        for n,o in controls.items():
            loc,rot,scale,action,nla=saved[n]
            if o.animation_data: o.animation_data.action=action; o.animation_data.use_nla=nla
            o.location=loc; o.rotation_euler=rot; o.scale=scale
        scene.frame_set(frame)
        bpy.context.window.scene=original_scene
if __name__=='__main__': export()
