"""FLP V5 add-on: export the CURRENT scene, never regenerate it.
Open this saved script in Blender's Text Editor, then Alt+P.
"""
import bpy
import json, struct, tempfile
from mathutils import Vector
from pathlib import Path
from collections import defaultdict, Counter

# FIDELITY retains all supported lamps; BALANCED limits punctual lights.
# Both preserve all visible meshes, positions and fixture metadata.
# Procedural materials are converted to shared PBR texture tiles on export copies.
PROFILE = 'BALANCED'  # FIDELITY / BALANCED
MAX_REALTIME_LIGHTS = 16
FORMATS = ('GLB', 'GLTF_SEPARATE')  # or ('GLB',) for website deployment
DRACO = False  # requires Draco decoder in your future web loader
OUTPUT_NAME = 'Florida_House_V5_Textured'

# Shared PBR texture tiles, baked without any scene lighting.
BAKE_TEXTURES = True
BAKE_NORMAL = True
TEXTURE_RESOLUTION = 512
ROOF_TEXTURE_RESOLUTION = 1024
PAVEMENT_TEXTURE_RESOLUTION = 1024
BAKE_SAMPLES = 16
# Add staggered asphalt shingle tabs to V5's noise-only roof material.
ADD_ROOF_SHINGLE_PATTERN = True


def root_path():
    text = getattr(getattr(bpy.context, 'space_data', None), 'text', None)
    for p in (getattr(text, 'filepath', ''), globals().get('__file__', '')):
        if p:
            f = Path(bpy.path.abspath(p)).resolve()
            if f.is_file():
                return f.parent
    raise RuntimeError('Save and open export_optimized.py from your V5 folder.')


def gltf_doc(p):
    if p.suffix == '.gltf':
        return json.loads(p.read_text(encoding='utf-8'))
    with p.open('rb') as f:
        magic, version, _ = struct.unpack('<4sII', f.read(12))
        n, kind = struct.unpack('<I4s', f.read(8))
        if magic != b'glTF' or version != 2 or kind != b'JSON':
            raise RuntimeError('Invalid GLB: ' + str(p))
        return json.loads(f.read(n))


def choose_lights(lights):
    if PROFILE == 'FIDELITY':
        return set(lights)
    if PROFILE != 'BALANCED' or MAX_REALTIME_LIGHTS < 0:
        raise ValueError('Invalid PROFILE or light budget')
    # Round robin among groups, spreading selections along each installation.
    groups = defaultdict(list)
    for obj in lights:
        groups[str(obj.get('flp_group', 'BASE'))].append(obj)
    chosen = set()
    while len(chosen) < min(MAX_REALTIME_LIGHTS, len(lights)):
        for group in sorted(groups):
            candidates = [o for o in groups[group] if o not in chosen]
            if not candidates:
                continue
            previous = [o for o in chosen if o in groups[group]]
            if previous:
                pick = max(candidates, key=lambda o: min((o.matrix_world.translation-p.matrix_world.translation).length_squared for p in previous))
            else:
                pick = max(candidates, key=lambda o: o.data.energy)
            chosen.add(pick)
            if len(chosen) >= MAX_REALTIME_LIGHTS:
                break
    return chosen



def principled(mat):
    if not mat or not mat.use_nodes or not mat.node_tree:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def needs_bake(mat):
    bs = principled(mat)
    if bs is None:
        return False
    # V5 uses Noise -> ColorRamp and Noise -> Bump; leave already portable
    # image textures and all emission-only LED materials alone.
    return any(n.type in {'TEX_NOISE','TEX_VORONOI','TEX_BRICK','TEX_WAVE'}
               for n in mat.node_tree.nodes) and any(bs.inputs[k].is_linked for k in ('Base Color','Normal'))


def tile_size(mat):
    return 1.2 if 'shingle' in mat.name.lower() or 'roof' in mat.name.lower() else 1.0


def resolution(mat):
    n = mat.name.lower()
    if 'shingle' in n or 'roof' in n: return ROOF_TEXTURE_RESOLUTION
    if 'brick' in n or 'paver' in n: return PAVEMENT_TEXTURE_RESOLUTION
    return TEXTURE_RESOLUTION


def roof_pattern(mat):
    # V5 roof had horizontal course geometry but only noise shading. Add
    # staggered rectangular shingle tabs in a shared repeating texture tile.
    tree=mat.node_tree; nodes=tree.nodes; links=tree.links; bs=principled(mat)
    tc=nodes.new('ShaderNodeTexCoord'); brick=nodes.new('ShaderNodeTexBrick')
    brick.offset=.5; brick.offset_frequency=2
    brick.inputs['Scale'].default_value=1
    brick.inputs['Brick Width'].default_value=.25
    brick.inputs['Row Height'].default_value=.125
    brick.inputs['Mortar Size'].default_value=.004
    brick.inputs['Mortar Smooth'].default_value=.002
    brick.inputs['Color1'].default_value=(.045,.050,.060,1)
    brick.inputs['Color2'].default_value=(.095,.10,.115,1)
    brick.inputs['Mortar'].default_value=(.022,.025,.03,1)
    links.new(tc.outputs['UV'],brick.inputs['Vector'])
    mix=nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=.35
    links.new(brick.outputs['Color'],mix.inputs[1])
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=160
    links.new(tc.outputs['UV'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],mix.inputs[2])
    links.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump'); bump.invert=True; bump.inputs['Strength'].default_value=.45; bump.inputs['Distance'].default_value=.008
    links.new(brick.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal'])


def bake_tile(scene, mat, images, mats, folder):
    # Bake a shared 1m tile rather than a unique 2K atlas per object.
    # Source noise scale is sampled on the helper plane; UV tiling approximates
    # the original 3D object-space noise while keeping download size low.
    work=mat.copy(); mats.append(work); work.name=mat.name+'_FLP_BAKE_SOURCE'
    if ADD_ROOF_SHINGLE_PATTERN and ('shingle' in mat.name.lower() or 'roof' in mat.name.lower()): roof_pattern(work)
    size=tile_size(mat); data=bpy.data.meshes.new('FLP_BakeTile')
    data.from_pydata([(0,0,0),(size,0,0),(size,size,0),(0,size,0)],[],[(0,1,2,3)]); data.update()
    uv=data.uv_layers.new(name='UVMap')
    for i,co in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=co
    obj=bpy.data.objects.new('FLP_BakeTile',data);scene.collection.objects.link(obj);data.materials.append(work)
    tree=work.node_tree;bs=principled(work);out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    original=out.inputs['Surface'].links[0].from_socket
    node=tree.nodes.new('ShaderNodeTexImage'); node.select=True
    result={}
    try:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        scene.render.engine='CYCLES';scene.cycles.samples=BAKE_SAMPLES
        scene.render.bake.use_selected_to_active=False
        for kind in ('color','normal'):
            if kind=='normal' and (not BAKE_NORMAL or not bs.inputs['Normal'].is_linked): continue
            res=resolution(mat); image=bpy.data.images.new(mat.name+'_'+kind,width=res,height=res,alpha=False);images.append(image)
            image.colorspace_settings.name='sRGB' if kind=='color' else 'Non-Color'
            node.image=image;tree.nodes.active=node
            if kind=='color':
                emit=tree.nodes.new('ShaderNodeEmission');emit.inputs['Strength'].default_value=1
                src=bs.inputs['Base Color'];emit.inputs['Color'].default_value=src.default_value
                if src.is_linked: tree.links.new(src.links[0].from_socket,emit.inputs['Color'])
                tree.links.new(emit.outputs[0],out.inputs['Surface'])
            else: tree.links.new(original,out.inputs['Surface'])
            tree.nodes.active=node
            if 'FINISHED' not in bpy.ops.object.bake(type='EMIT' if kind=='color' else 'NORMAL',margin=8,normal_space='TANGENT'):
                raise RuntimeError('Texture bake failed: '+mat.name+' '+kind)
            image.file_format='PNG'; image.filepath_raw=str(Path(folder)/f'tile_{len(images):04d}.png');image.save();image.pack();result[kind]=image
        portable=mat.copy(); mats.append(portable);portable.name=mat.name+'_WEB_PBR';t=portable.node_tree;b=principled(portable)
        for key in ('Base Color','Normal'):
            for link in list(b.inputs[key].links):t.links.remove(link)
        uvnode=t.nodes.new('ShaderNodeUVMap');uvnode.uv_map='FLP_WebUV'
        for kind,image in result.items():
            tex=t.nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='REPEAT';t.links.new(uvnode.outputs['UV'],tex.inputs['Vector'])
            if kind=='color':t.links.new(tex.outputs['Color'],b.inputs['Base Color'])
            else:
                normal=t.nodes.new('ShaderNodeNormalMap');normal.uv_map='FLP_WebUV';t.links.new(tex.outputs['Color'],normal.inputs['Color']);t.links.new(normal.outputs['Normal'],b.inputs['Normal'])
        return portable
    finally:
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(data)


def project_uv(obj):
    # Per-face planar mapping in world meters. Roof slopes use their own
    # tangent plane, ground uses XY. Only temporary meshes are changed.
    mesh=obj.data; uv=mesh.uv_layers.get('FLP_WebUV') or mesh.uv_layers.new(name='FLP_WebUV')
    mesh.uv_layers.active=uv;uv.active_render=True
    transform=obj.matrix_world; normal_matrix=transform.to_3x3().inverted_safe().transposed()
    for poly in mesh.polygons:
        n=(normal_matrix@poly.normal).normalized()
        if abs(n.z)>.999: u=Vector((1,0,0));v=Vector((0,1,0))
        else:
            u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
            if v.z<0: u=-u;v=-v
        mat=mesh.materials[poly.material_index] if poly.material_index<len(mesh.materials) else None
        size=tile_size(mat) if mat else 1.0
        for idx in poly.loop_indices:
            pos=transform@mesh.vertices[mesh.loops[idx].vertex_index].co
            uv.data[idx].uv=(pos.dot(u)/size,pos.dot(v)/size)


def run():
    if bpy.context.mode != 'OBJECT':
        raise RuntimeError('Switch to Object Mode first.')
    window = bpy.context.window
    if window is None:
        raise RuntimeError('Run inside Blender UI.')
    source = window.scene
    objects = [o for o in source.objects if 'flp_group' in o and o.type in {'MESH','CURVE','LIGHT','CAMERA','EMPTY'}]
    if not objects:
        raise RuntimeError('No tagged V5 objects. Run main.py first or use V5 export_web.py to prepare all systems.')
    out = root_path() / 'output' / 'optimized' / PROFILE.lower()
    out.mkdir(parents=True, exist_ok=True)
    if any(f not in ('GLB','GLTF_SEPARATE') for f in FORMATS):
        raise ValueError('Unsupported export format')
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if DRACO and 'export_draco_mesh_compression_enable' not in props:
        raise RuntimeError('Draco unavailable; set DRACO=False and run again.')
    lights = [o for o in objects if o.type == 'LIGHT' and o.data.type in {'POINT','SPOT','SUN'}]
    chosen = choose_lights(lights)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    temporary = bpy.data.scenes.new('FLP_TEMP_EXPORT')
    copies, meshes, records, reports = [], [], [], []
    materials, images, baked = [], [], {}
    tile_tmp = tempfile.TemporaryDirectory(prefix="flp_bake_")
    expected = set()
    try:
        for index, o in enumerate(objects, 1):
            export_id = f'FLP_NODE_{index:06d}'
            record = dict(id=export_id, name=o.name, group=str(o['flp_group']), role=str(o.get('flp_role','GEOMETRY')), fixture=str(o.get('flp_fixture_id','')), source_id=str(o.get('flp_id',o.name)))
            if o.type == 'LIGHT':
                p = o.matrix_world.translation
                record.update(light_type=o.data.type, blender_energy=o.data.energy, color=list(o.data.color), position_gltf_m=[p.x,p.z,-p.y], exported=o in chosen)
                if o not in chosen:
                    records.append(record)
                    continue
            if o.type == 'CURVE':
                data = bpy.data.meshes.new_from_object(o.evaluated_get(depsgraph), depsgraph=depsgraph)
                meshes.append(data)
                cp = bpy.data.objects.new(o.name + '_EXPORT', data)
                for k in o.keys(): cp[k] = o[k]
            elif o.type == 'MESH' and BAKE_TEXTURES and any(needs_bake(m) for m in o.data.materials):
                data = bpy.data.meshes.new_from_object(o.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
                meshes.append(data)
                cp = bpy.data.objects.new(o.name + '_EXPORT', data)
                for k in o.keys(): cp[k] = o[k]
            else:
                cp = o.copy()
            copies.append(cp)
            temporary.collection.objects.link(cp)
            cp.parent = None
            cp.matrix_world = o.matrix_world.copy()
            cp.hide_viewport = False; cp.hide_render = False
            cp['flp_export_id'] = export_id
            cp['flp_original_name'] = o.name
            cp['flp_id'] = export_id
            record['exported'] = True
            records.append(record); expected.add(export_id)
        window.scene = temporary
        if BAKE_TEXTURES:
            bpy.context.view_layer.update()
            for cp in copies:
                if cp.type != 'MESH' or not any(needs_bake(m) for m in cp.data.materials): continue
                # Curves and evaluated meshes already own independent mesh data.
                if cp.data not in meshes:
                    cp.data=cp.data.copy();meshes.append(cp.data)
                project_uv(cp)
                for i,mat in enumerate(list(cp.data.materials)):
                    if not needs_bake(mat): continue
                    if mat not in baked:
                        print('FLP baking material:',mat.name)
                        baked[mat]=bake_tile(temporary,mat,images,materials,tile_tmp.name)
                    cp.data.materials[i]=baked[mat]
        for fmt in FORMATS:
            path = out / (OUTPUT_NAME + ('.glb' if fmt == 'GLB' else '.gltf'))
            options = dict(filepath=str(path), export_format=fmt, export_extras=True, export_lights=True, export_cameras=True, export_materials='EXPORT', export_apply=True, export_animations=False, export_yup=True, use_selection=False)
            optional = dict(export_draco_mesh_compression_enable=DRACO, export_draco_mesh_compression_level=6, export_draco_position_quantization=20, export_draco_normal_quantization=14, export_draco_texcoord_quantization=16, export_draco_color_quantization=12, export_gpu_instances=False, export_shared_accessors=True, export_use_gltfpack=False, use_active_scene=True)
            options.update({k:v for k,v in optional.items() if k in props})
            if 'FINISHED' not in bpy.ops.export_scene.gltf(**options):
                raise RuntimeError('Export failed: '+str(path))
            doc = gltf_doc(path)
            extras = [n.get('extras',{}) for n in doc.get('nodes',[])]
            actual = {e.get('flp_export_id') for e in extras}
            if expected - actual:
                raise RuntimeError(f'{path.name}: {len(expected-actual)} expected metadata IDs missing; inspect exporter warnings.')
            ext = doc.get('extensionsUsed',[])
            textured_count = sum('baseColorTexture' in m.get('pbrMetallicRoughness',{}) for m in doc.get('materials',[]))
            if baked and not textured_count: raise RuntimeError('No base color textures found in export; check glTF exporter warnings.')
            reports.append(dict(file=path.name, file_bytes=path.stat().st_size, nodes=len(extras), mesh_count=len(doc.get('meshes',[])), punctual_lights=len(doc.get('extensions',{}).get('KHR_lights_punctual',{}).get('lights',[])), extensions=ext, textured_material_count=textured_count, draco_used='KHR_draco_mesh_compression' in ext, external_buffers=[b.get('uri') for b in doc.get('buffers',[]) if b.get('uri')], external_images=[i.get('uri') for i in doc.get('images',[]) if i.get('uri')]))
        modes = {'NONE':[], 'HOLIDAY':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY'], 'EVERYDAY':['EVERYDAY'], 'LANDSCAPE':['EVERYDAY'], 'PERMANENT':['PERMANENT'], 'FULL_SHOWCASE':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY','PERMANENT']}
        available = sorted({r['group'] for r in records if r['exported']})
        manifest = dict(profile=PROFILE, baked_materials=[m.name for m in baked], bake_normal=BAKE_NORMAL, available_groups=available, missing_full_showcase_groups=sorted(set(modes['FULL_SHOWCASE'])-set(available)), modes=modes, objects=records, exports=reports, source_light_count=len(lights), selected_light_count=len(chosen), group_counts=dict(Counter(r['group'] for r in records if r['exported'])))
        (out/'lighting_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('FLP export complete:',out, 'groups:',available, 'lights:',len(chosen),'/',len(lights))
        if manifest['missing_full_showcase_groups']: print('Missing optional modes:',manifest['missing_full_showcase_groups'])
    finally:
        window.scene = source
        for cp in copies: bpy.data.objects.remove(cp,do_unlink=True)
        bpy.data.scenes.remove(temporary)
        for m in meshes:
            if m.users == 0: bpy.data.meshes.remove(m)
        for mat in reversed(materials):
            if mat.users == 0: bpy.data.materials.remove(mat)
        for image in images:
            if image.users == 0: bpy.data.images.remove(image)
        tile_tmp.cleanup()

if __name__ == '__main__':
    run()
