import bpy
import math
from mathutils import Vector

PREFIX = 'FLP | '

def collection(name):
    name = PREFIX + name
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

def clear_generated():
    # Remove only objects exclusively owned by our marked collections.
    for c in list(bpy.context.scene.collection.children):
        if not c.name.startswith(PREFIX):
            continue
        for obj in list(c.objects):
            if len(obj.users_collection) == 1:
                bpy.data.objects.remove(obj, do_unlink=True)
            else:
                c.objects.unlink(obj)
        bpy.context.scene.collection.children.unlink(c)
        if c.users == 0:
            bpy.data.collections.remove(c)
    # Reclaim unused generated data only.
    for library in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for block in list(library):
            if block.users == 0 and block.name.startswith('FLP_'):
                library.remove(block)

def move(obj, coll, name, mat=None):
    obj.name = 'FLP_' + name
    if obj.data: obj.data.name = obj.name
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    if mat is not None: obj.data.materials.append(mat)
    return obj

def box(name, loc, size, mat, coll, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = move(bpy.context.object, coll, name, mat)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new('Soft edges', 'BEVEL'); mod.width=bevel; mod.segments=2
    return obj

def mesh(name, verts, faces, mat, coll):
    data=bpy.data.meshes.new('FLP_'+name)
    data.from_pydata(verts, [], faces); data.update()
    obj=bpy.data.objects.new('FLP_'+name,data); coll.objects.link(obj)
    if mat is not None: data.materials.append(mat)
    return obj

def sphere(name, loc, size, mat, coll, segments=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    obj=move(bpy.context.object,coll,name,mat); obj.scale=size
    for p in obj.data.polygons: p.use_smooth=True
    return obj

def rod(name, a, b, radius, mat, coll, vertices=12):
    a,b=Vector(a),Vector(b); d=b-a
    if d.length < 1e-6: return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=d.length, location=(a+b)/2)
    obj=move(bpy.context.object,coll,name,mat)
    obj.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return obj

def curve(name, points, radius, mat, coll):
    data=bpy.data.curves.new('FLP_'+name,'CURVE'); data.dimensions='3D'; data.bevel_depth=radius; data.bevel_resolution=2
    sp=data.splines.new('POLY'); sp.points.add(len(points)-1)
    for p, co in zip(sp.points,points): p.co=(*co,1)
    obj=bpy.data.objects.new('FLP_'+name,data); coll.objects.link(obj)
    if mat: data.materials.append(mat)
    return obj

def light(name, kind, loc, target, energy, color, coll, size=.1, angle=55):
    data=bpy.data.lights.new('FLP_'+name, kind); data.energy=energy; data.color=color
    obj=bpy.data.objects.new('FLP_'+name,data); coll.objects.link(obj); obj.location=loc
    if target is not None: obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA': data.shape='DISK'; data.size=size
    if kind in ('POINT','SPOT'): data.shadow_soft_size=size
    if kind=='SPOT': data.spot_size=math.radians(angle); data.spot_blend=.45
    return obj

def inches(n): return n*.0254

def points_along(a,b,spacing):
    a,b=Vector(a),Vector(b); length=(b-a).length
    if spacing <= 0: raise ValueError('Spacing must be positive')
    if length < 1e-6: return []
    n=max(1, int(length/spacing+.5))
    return [a.lerp(b,(i+.5)/n) for i in range(n)]
