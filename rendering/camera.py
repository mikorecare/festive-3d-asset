import bpy
from mathutils import Vector
from utils import collection

def setup_camera():
    c=collection('Camera'); data=bpy.data.cameras.new('FLP_Camera');o=bpy.data.objects.new('FLP_Camera',data);c.objects.link(o)
    o.location=(13,-23,6.1);o.rotation_euler=(Vector((0,-.4,1.5))-o.location).to_track_quat('-Z','Y').to_euler();data.lens=37;data.clip_end=150
    bpy.context.scene.camera=o
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
    return o
