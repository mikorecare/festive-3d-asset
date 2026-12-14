import bpy
from utils import collection,light

def setup_environment(mode):
    scene=bpy.context.scene;c=collection('Environment')
    world=bpy.data.worlds.get('FLP_Sky') or bpy.data.worlds.new('FLP_Sky');scene.world=world; world.use_nodes=True
    nodes=world.node_tree.nodes;nodes.clear();bg=nodes.new('ShaderNodeBackground');out=nodes.new('ShaderNodeOutputWorld');world.node_tree.links.new(bg.outputs[0],out.inputs['Surface'])
    if mode=='DAY':
        bg.inputs[0].default_value=(.42,.63,.94,1);bg.inputs[1].default_value=.48
        light('Sun','SUN',(-7,-10,12),(0,0,0),2.2,(1,.89,.75),c)
    elif mode=='DUSK':
        bg.inputs[0].default_value=(.12,.24,.48,1);bg.inputs[1].default_value=.32
        light('Dusk soft fill','AREA',(-5,-7,8),(0,0,1.5),600,(.64,.76,1),c,8)
    elif mode=='NIGHT':
        bg.inputs[0].default_value=(.028,.05,.12,1);bg.inputs[1].default_value=.35
        light('Moon soft fill','AREA',(-5,-8,9),(0,0,1.5),320,(.52,.66,1),c,8)
    else:raise ValueError('TIME_OF_DAY must be DAY, DUSK or NIGHT')
