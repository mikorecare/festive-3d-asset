import bpy

def setup_render(config,root):
    s=bpy.context.scene;s.render.engine=config.ENGINE
    if config.ENGINE=='CYCLES':
        c=s.cycles;c.samples=config.SAMPLES;c.preview_samples=config.PREVIEW_SAMPLES;c.use_denoising=True
        if hasattr(c,'use_preview_denoising'): c.use_preview_denoising=True
        if hasattr(c,'adaptive_threshold'): c.adaptive_threshold=.02
    s.render.resolution_x,s.render.resolution_y=config.RESOLUTION;s.render.resolution_percentage=config.RESOLUTION_PERCENT
    s.render.image_settings.file_format='PNG';s.render.filepath=str(root/'output'/'Florida_House.png')
    s.render.film_transparent=False
    try:s.view_settings.view_transform='AgX'
    except (TypeError,ValueError):pass
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS';s.unit_settings.scale_length=1
