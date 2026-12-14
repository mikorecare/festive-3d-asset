"""FLP V5 add-on: export the CURRENT scene, never regenerate it.
Open this saved script in Blender's Text Editor, then Alt+P.
"""
import bpy
import json, struct
from pathlib import Path
from collections import defaultdict, Counter

# FIDELITY retains all supported lamps; BALANCED limits punctual lights.
# Both preserve all visible meshes, positions, materials and fixture metadata.
PROFILE = 'BALANCED'  # FIDELITY / BALANCED
MAX_REALTIME_LIGHTS = 16
FORMATS = ('GLB', 'GLTF_SEPARATE')  # or ('GLB',) for website deployment
DRACO = True  # requires Draco decoder in your future web loader
OUTPUT_NAME = 'Florida_House_Optimized'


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
            reports.append(dict(file=path.name, file_bytes=path.stat().st_size, nodes=len(extras), mesh_count=len(doc.get('meshes',[])), punctual_lights=len(doc.get('extensions',{}).get('KHR_lights_punctual',{}).get('lights',[])), extensions=ext, draco_used='KHR_draco_mesh_compression' in ext, external_buffers=[b.get('uri') for b in doc.get('buffers',[]) if b.get('uri')], external_images=[i.get('uri') for i in doc.get('images',[]) if i.get('uri')]))
        modes = {'NONE':[], 'HOLIDAY':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY'], 'EVERYDAY':['EVERYDAY'], 'LANDSCAPE':['EVERYDAY'], 'PERMANENT':['PERMANENT'], 'FULL_SHOWCASE':['C9','GROUND_STAKE','WREATH','BOW','MINI','BURST','PALM_TRUNK','PALM_FROND','EVERYDAY','PERMANENT']}
        available = sorted({r['group'] for r in records if r['exported']})
        manifest = dict(profile=PROFILE, available_groups=available, missing_full_showcase_groups=sorted(set(modes['FULL_SHOWCASE'])-set(available)), modes=modes, objects=records, exports=reports, source_light_count=len(lights), selected_light_count=len(chosen), group_counts=dict(Counter(r['group'] for r in records if r['exported'])))
        (out/'lighting_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('FLP export complete:',out, 'groups:',available, 'lights:',len(chosen),'/',len(lights))
        if manifest['missing_full_showcase_groups']: print('Missing optional modes:',manifest['missing_full_showcase_groups'])
    finally:
        window.scene = source
        for cp in copies: bpy.data.objects.remove(cp,do_unlink=True)
        bpy.data.scenes.remove(temporary)
        for m in meshes:
            if m.users == 0: bpy.data.meshes.remove(m)

if __name__ == '__main__':
    run()
