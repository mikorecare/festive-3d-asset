import bpy

def material(name, color, rough=.6, metallic=0, emission=0, texture=None):
    name='FLP_'+name
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True
    t=m.node_tree; t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial'); out.location=(450,0)
    bs=t.nodes.new('ShaderNodeBsdfPrincipled'); bs.location=(170,0)
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    if emission:
        bs.inputs['Emission Color'].default_value=(*color,1); bs.inputs['Emission Strength'].default_value=emission
    t.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    if texture:
        scale, strength, distance=texture
        tc=t.nodes.new('ShaderNodeTexCoord'); tc.location=(-680,0)
        noise=t.nodes.new('ShaderNodeTexNoise'); noise.location=(-480,0); noise.inputs['Scale'].default_value=scale; noise.inputs['Detail'].default_value=3
        t.links.new(tc.outputs['Object'],noise.inputs['Vector'])
        ramp=t.nodes.new('ShaderNodeValToRGB'); ramp.location=(-260,150)
        ramp.color_ramp.elements[0].color=(*(c*.65 for c in color),1)
        ramp.color_ramp.elements[1].color=(*(min(c*1.18,1) for c in color),1)
        t.links.new(noise.outputs['Fac'],ramp.inputs[0]); t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        bump=t.nodes.new('ShaderNodeBump'); bump.location=(-60,-150); bump.inputs['Strength'].default_value=strength; bump.inputs['Distance'].default_value=distance
        t.links.new(noise.outputs['Fac'],bump.inputs['Height']); t.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

def build():
    return dict(stucco=material('Stucco',(.76,.72,.65),texture=(70,.3,.015)),
        stone=material('Charcoal stone',(.18,.19,.18),texture=(15,.45,.035)),
        roof=material('Roof',(.085,.095,.11),texture=(35,.3,.018)),
        trim=material('Cream trim',(.85,.83,.76)), metal=material('Dark aluminum',(.055,.065,.07),.3,.6),
        glass=material('Reflective window',(.075,.12,.15),.13,.4), wood=material('Entry wood',(.26,.13,.065),texture=(12,.3,.018)),
        garage=material('Garage',(.62,.60,.55),.38), soil=material('Mulch',(.085,.048,.025),texture=(35,.6,.04)),
        lawn=material('Lawn base',(.12,.22,.045),texture=(18,.5,.045)),
        grass=[material('Grass'+str(i),c,.86) for i,c in enumerate([(.10,.24,.025),(.17,.32,.045),(.07,.18,.02),(.24,.35,.06)])],
        pavers=[material('Paver'+str(i),c,.82,texture=(36,.35,.018)) for i,c in enumerate([(.37,.32,.26),(.47,.42,.35),(.32,.30,.27),(.51,.46,.39)])],
        leaf=[material('Leaf'+str(i),c,.7) for i,c in enumerate([(.07,.24,.035),(.12,.34,.045),(.20,.37,.055)])],
        bark=material('Palm bark',(.30,.23,.14),texture=(18,.6,.05)),
        red=material('Velvet red',(.5,.015,.025),.8), wire=material('Green wire',(.025,.07,.025)),
        socket=material('Socket',(.035,.045,.035),.5))
