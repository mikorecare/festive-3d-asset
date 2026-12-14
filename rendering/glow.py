import bpy

def setup_glow(config):
    # Blender 5.x uses a compositor node group assigned to the scene.
    s=bpy.context.scene
    if not hasattr(s,'compositing_node_group'):
        print('FLP: compositor group API unavailable; glow skipped.');return
    old=s.compositing_node_group
    if not config.GLOW_ENABLED:
        if old and old.name.startswith('FLP_Glow'):s.compositing_node_group=None
        return
    if old and not old.name.startswith('FLP_Glow'):
        print('FLP: existing user compositor preserved; glow skipped.');return
    group=bpy.data.node_groups.new('FLP_Glow','CompositorNodeTree')
    try:
        group.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        src=group.nodes.new('CompositorNodeRLayers');src.location=(-350,0)
        glare=group.nodes.new('CompositorNodeGlare');glare.location=(-50,0);glare.glare_type='FOG_GLOW'
        if glare.inputs.get('Threshold'):glare.inputs['Threshold'].default_value=config.GLOW_THRESHOLD
        elif hasattr(glare,'threshold'):glare.threshold=config.GLOW_THRESHOLD
        out=group.nodes.new('NodeGroupOutput');out.location=(230,0)
        group.links.new(src.outputs['Image'],glare.inputs['Image']);group.links.new(glare.outputs['Image'],out.inputs['Image'])
        s.compositing_node_group=group
        if old and old.users==0:bpy.data.node_groups.remove(old)
    except (RuntimeError,TypeError,AttributeError,KeyError,ValueError) as e:
        if group.users==0:bpy.data.node_groups.remove(group)
        print('FLP: optional glow setup unavailable:',e)
