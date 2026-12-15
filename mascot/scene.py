"""Build and preview without modifying the existing FLP house scene."""
import bpy
from .model import Builder
from .animations import CLIPS,samples,FPS

SCENE_NAME='FLP_Festivo_Studio'

def build_scene():
    # A fresh scene avoids deleting or altering the V5 house.
    scene=bpy.data.scenes.new(SCENE_NAME)
    if bpy.context.window is None: raise RuntimeError('Run from a Blender window or background session with a window context.')
    bpy.context.window.scene=scene
    scene.render.fps=FPS
    scene.frame_start=0; scene.frame_end=90
    collection=bpy.data.collections.new('Festivo_Character'); scene.collection.children.link(collection)
    builder=Builder(collection); root,controls=builder.build()
    # Store rest transforms for repeatable export and animation preview.
    for name,o in controls.items():
        o['festivo_rest_location']=list(o.location)
        o['festivo_rest_rotation']=list(o.rotation_euler)
        o['festivo_rest_scale']=list(o.scale)
    scene['festivo_scene']=True
    scene.frame_set(0)
    return scene,root,controls

def get_controls(scene):
    return {o['festivo_control']:o for o in scene.objects if 'festivo_control' in o}

def get_rest(controls):
    return {n:{'translation':list(o['festivo_rest_location']),'rotation':list(o['festivo_rest_rotation']),'scale':list(o['festivo_rest_scale'])} for n,o in controls.items()}

def reset_pose(scene):
    controls=get_controls(scene); rest=get_rest(controls)
    for name,o in controls.items():
        o.animation_data_clear(); o.location=rest[name]['translation']; o.rotation_euler=rest[name]['rotation']; o.scale=rest[name]['scale']
    scene.frame_set(0)
    return controls,rest

def preview_clip(scene,name):
    """Replace preview keyframes only; generated web clips remain unchanged."""
    controls,rest=reset_pose(scene); times,poses=samples(name)
    for i,pose in enumerate(poses):
        frame=1+round(times[i]*FPS)
        for (key,path),v in pose.items():
            o=controls[key]; base=rest[key][path]
            attr={'translation':'location','rotation':'rotation_euler','scale':'scale'}[path]
            setattr(o,attr,tuple(a*b if path=='scale' else a+b for a,b in zip(base,v)))
            o.keyframe_insert(data_path=attr,frame=frame)
    scene.frame_start=1; scene.frame_end=1+round(CLIPS[name][0]*FPS); scene.frame_set(1)
