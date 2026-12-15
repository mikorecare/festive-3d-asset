"""Run in Blender: create a separate Festivo scene, leaving house untouched."""
import sys
from pathlib import Path
import bpy

def script_dir():
    if '__file__' in globals() and Path(__file__).is_file(): return Path(__file__).resolve().parent
    text=getattr(bpy.context.space_data,'text',None)
    if text and text.filepath: return Path(bpy.path.abspath(text.filepath)).resolve().parent
    raise RuntimeError('Open main_festivo.py from disk in Blender before running.')

ROOT=script_dir()
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from mascot.scene import build_scene,preview_clip

# Set to a clip name (e.g. 'Walk') to generate Blender preview keyframes.
PREVIEW_CLIP = 'Walk'
if __name__=='__main__':
    scene,root,controls=build_scene()
    if PREVIEW_CLIP: preview_clip(scene,PREVIEW_CLIP)
    print('Festivo created in',scene.name,'with',len(controls),'rig controls. House scene untouched.')
