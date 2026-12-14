"""Build every mode and export, or export the current manually edited scene."""
import bpy,sys,json,struct
from pathlib import Path
text=getattr(getattr(bpy.context,'space_data',None),'text',None)
ROOT=Path(bpy.path.abspath(getattr(text,'filepath','') or __file__)).resolve().parent
sys.path.insert(0,str(ROOT))
import importlib
sys.modules.pop('main',None)
from main import generate,cfg
from products import SPECS
from reference_scene import MODES,PALETTES
REBUILD_ALL = True # False preserves your manually edited existing tagged scene
PREPARE_ONLY = False # True selects export objects without writing files
if REBUILD_ALL:generate(True)
objects=[o for o in bpy.context.scene.objects if 'flp_group' in o]
if not objects:raise RuntimeError('No tagged objects; build the scene first.')
bpy.ops.object.select_all(action='DESELECT')
for o in objects:
    o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.select_set(True)
# Explicit curve conversion; only selected generated curves.
curves=[o for o in objects if o.type=='CURVE']
if curves:
    bpy.ops.object.select_all(action='DESELECT')
    for o in curves:o.select_set(True)
    bpy.context.view_layer.objects.active=curves[0];bpy.ops.object.convert(target='MESH')
objects=[o for o in bpy.context.scene.objects if 'flp_group' in o]
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
out=ROOT/'output'/'web';out.mkdir(parents=True,exist_ok=True)
# Do not overwrite procedural materials; exporter uses supported PBR fallback.
for fmt in (() if PREPARE_ONLY else cfg.EXPORT_FORMATS):
    p=out/('Florida_House'+('.glb' if fmt=='GLB' else '.gltf'))
    result=bpy.ops.export_scene.gltf(filepath=str(p),export_format=fmt,use_selection=True,export_extras=True,export_lights=True,export_materials='EXPORT',export_apply=True,export_animations=False)
    if 'FINISHED' not in result:raise RuntimeError('Export failed')
    if fmt=='GLB':
        with p.open('rb') as f:f.read(12);n,k=struct.unpack('<I4s',f.read(8));doc=json.loads(f.read(n))
    else:doc=json.loads(p.read_text())
    expected={o['flp_group'] for o in objects};actual={n.get('extras',{}).get('flp_group') for n in doc.get('nodes',[])}
    if expected-actual:raise RuntimeError('Missing groups: '+str(expected-actual))
(out/'lighting_manifest.json').write_text(json.dumps({'modes':MODES,'palettes':PALETTES,'products':SPECS,'objects':[{'name':o.name,'group':o['flp_group'],'role':o['flp_role'],'fixture':o.get('flp_fixture_id','')} for o in objects]},indent=2))
print('FLP export ready:',out)
