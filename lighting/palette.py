from materials.library import material

PALETTES = {'WARM_WHITE':[(1,.72,.40)], 'PURE_WHITE':[(1,1,1)], 'CHRISTMAS':[(1,.035,.015),(.025,1,.07),(1,.82,.57)], 'RGB':[(1,.025,.025),(.025,1,.08),(.04,.14,1)], 'RED_GREEN':[(1,.035,.015),(.025,1,.07)], 'MULTI':[(1,.03,.02),(.02,1,.06),(.04,.14,1),(1,.55,.04)], 'PATRIOTIC':[(1,.025,.025),(1,1,1),(.04,.14,1)], 'THANKSGIVING':[(1,.28,.035),(1,.72,.32)], 'GREEN':[(.025,1,.07)]}

def colors(name): return PALETTES[name]
def lamps(name, strength=4, family='Lamp'):
    return [material(f'{family} {name} {i}', c,.24,emission=strength) for i,c in enumerate(colors(name))]
