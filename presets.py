HOLIDAY_KEYS=('SHOW_C9_LIGHTS','SHOW_WREATHS','SHOW_BOWS','SHOW_GARLANDS','SHOW_TREE_WRAP_LIGHTS','SHOW_BUSH_LIGHTS')
LANDSCAPE_KEYS=('SHOW_PATH_LIGHTS','SHOW_TREE_UPLIGHTS','SHOW_PALM_UPLIGHTS','SHOW_BUSH_UPLIGHTS')
ALL_KEYS=HOLIDAY_KEYS+LANDSCAPE_KEYS+('SHOW_PERMANENT_LIGHTS',)
PRESETS={
 'NONE':(), 'EVERYDAY':LANDSCAPE_KEYS, 'LANDSCAPE':LANDSCAPE_KEYS,
 'PERMANENT':('SHOW_PERMANENT_LIGHTS',),
 'HOLIDAY':HOLIDAY_KEYS+LANDSCAPE_KEYS,
 'FULL_SHOWCASE':ALL_KEYS,
}
def resolve(config):
    if config.SCENE_STYLE not in PRESETS:raise ValueError('Invalid SCENE_STYLE')
    holiday=config.HOLIDAY_MODE
    if holiday is None:holiday=config.SCENE_STYLE in ('HOLIDAY','FULL_SHOWCASE')
    defaults=set(PRESETS[config.SCENE_STYLE])
    if holiday and config.HOLIDAY_MODE is True:defaults.update(HOLIDAY_KEYS)
    flags={}
    for k in ALL_KEYS:
        val=getattr(config,k)
        if val is not None and not isinstance(val,bool):raise ValueError(k+' must be None, True or False')
        flags[k]=(k in defaults) if val is None else val
        if k in HOLIDAY_KEYS and not holiday:flags[k]=False
    return flags
