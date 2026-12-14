import bpy, sys, importlib
from pathlib import Path

def root_path():
    text=getattr(getattr(bpy.context,'space_data',None),'text',None)
    for p in (getattr(text,'filepath',''),globals().get('__file__','')):
        if p:
            root=Path(bpy.path.abspath(p)).resolve().parent
            if (root/'reference_scene.py').exists():return root
    raise RuntimeError('Open the saved V3 main.py or export_web.py from the extracted folder.')
ROOT=root_path();sys.path.insert(0,str(ROOT))
for n in list(sys.modules):
    if n.split('.')[0] in {'config','utils','materials','lighting','landscaping','architecture','reference_scene','products','rendering','environment'}:sys.modules.pop(n,None)
importlib.invalidate_caches()
import config as cfg
from utils import clear_generated,collection,light
from reference_scene import build_scene
from rendering.settings import setup_render
from rendering.glow import setup_glow
from mathutils import Vector

def generate(all_systems=False):
    if not 6<=cfg.C9_SPACING_IN<=12:raise ValueError('C9 spacing must be 6–12 inches.')
    if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    clear_generated()
    # Remove only the untouched General startup cube, which otherwise blocks the entry.
    cube=bpy.data.objects.get('Cube')
    if cube and cube.type=='MESH' and len(cube.data.vertices)==8 and all(abs(v)<1e-5 for v in cube.location) and all(abs(v-2)<1e-5 for v in cube.dimensions) and all(abs(v)<1e-5 for v in cube.rotation_euler):
        bpy.data.objects.remove(cube,do_unlink=True)
    build_scene(cfg,all_systems)
    from environment.sky import setup_environment
    setup_environment(cfg.TIME_OF_DAY)
    if cfg.TIME_OF_DAY=='DUSK':
        world=bpy.context.scene.world;bg=world.node_tree.nodes.get('Background')
        if bg:bg.inputs[0].default_value=(.08,.13,.27,1);bg.inputs[1].default_value=.30
        light('Sunset warm fill','AREA',(-10,-9,7),(0,0,1.5),420,(1,.48,.22),collection('Environment'),8)
    col=collection('Camera');data=bpy.data.cameras.new('FLP_Camera');cam=bpy.data.objects.new('FLP_Camera',data);col.objects.link(cam);cam.location=(.8,-23,4.0);cam.rotation_euler=(Vector((0,-.5,2.2))-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=43;bpy.context.scene.camera=cam
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
    setup_render(cfg,ROOT);setup_glow(cfg)
    (ROOT/'output').mkdir(exist_ok=True);(ROOT/'projects').mkdir(exist_ok=True)
    print('FLP V3 generated')
if __name__=='__main__':
    generate()
    if cfg.SAVE_BLEND:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'projects'/'Florida_House.blend'))
    if cfg.RENDER_IMAGE:bpy.ops.render.render(write_still=True)
