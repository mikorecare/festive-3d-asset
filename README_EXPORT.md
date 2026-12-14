# FLP Blender Studio V5 — optimized export add-on

No changes to V5 main.py, config.py, products.py or the house/pavement/C9 positions. No JavaScript, MCP or external Python packages.

## Quick start
1. Copy `export_optimized.py` into your existing V5 folder beside `main.py`. Save your current `.blend` as a backup.
2. Generate your desired scene with V5 `main.py`, or open your saved manually edited V5 scene. For all modes in one file, start in a separate Blender project, use the original `export_web.py` with `REBUILD_ALL=True` and `PREPARE_ONLY=True`, run it once, then save the prepared scene. Do not rebuild after manual edits. The add-on exports only existing tagged objects, including hidden ones, not missing products.
3. Open the saved `export_optimized.py` in Blender Scripting > Text > Open; press Alt+P in Object Mode.
4. Find files under `output/optimized/balanced/` or `output/optimized/fidelity/`. GLB is self-contained; keep glTF with its BIN and any images. Read `lighting_manifest.json` for file sizes, node counts, available groups, omitted lamps and extensions.

## Profiles (edit at top of export_optimized.py)
- BALANCED: up to 16 actual punctual lamps, all visible bulb geometry and materials preserved. The omitted lights are recorded in metadata. Real-time surface illumination changes; compare against FIDELITY.
- FIDELITY: all supported punctual lamps, potentially hundreds; larger runtime cost. Area lights and Blender world/compositor do not transfer.
- DRACO=True: optional high-precision mesh compression; a compatible decoder is required on the website. Set False if Blender lacks Draco or your loader does not support it. Compression is not mathematically lossless. Check `draco_used` in manifest.
- FORMATS=('GLB',): recommended for deployment. Both formats by default for debugging.
- MAX_REALTIME_LIGHTS: change the budget (e.g. 8, 16, 32). Round-robin selection across light groups with spatial spread; not a physically equivalent replacement for every lamp.

## What is and isn't optimized
The script copies the tagged objects into a temporary scene, converts curve copies to meshes, keeps material slots and world transforms, exports custom properties and removes the temporary objects. Original V5 geometry is not decimated, joined, baked or regenerated. Shared accessors are requested when supported. GPU instancing is deliberately disabled to retain individual fixture nodes; a future exporter can implement instancing with an explicit instance-ID map. No texture baking, mesh merging or KTX2 conversion is implemented. Compression reduces download size but does not inherently reduce draw calls. No size/FPS guarantee. The scene must be compared in the target renderer.

Every exported node has flp_export_id, flp_original_name, flp_group, flp_role and existing flp_fixture_id where present. Individual C9 and ground-stake bulbs remain separate. Mini-light strings and some palm/burst LEDs are combined meshes in V5; control those by group/string unless restructured later. Materials may be shared; clone or otherwise isolate them on the web side for individual changes. Existing fixture IDs can repeat after manual duplication; export node IDs are unique per run, not permanent across rebuilds. Manifest records omitted lamps, with position in glTF Y-up coordinates; no real-time light node exists for an omitted lamp. Do not assume their original brightness is reproduced by the retained lights.

Blender procedural shaders, Cycles GI, compositor bloom, area lights and sky are not reproduced by standard glTF. For faithful roof/paver textures, bake to UV-mapped PBR images in a separate copy before exporting; this add-on does not bake. Do not bake switchable holiday illumination into base textures. Compare uncompressed FIDELITY vs BALANCED with the same web camera and environment.

## Manual fallback
Use a backup .blend; select the tagged objects you want, convert curve copies to mesh if needed. File > Export > glTF 2.0. Set Format GLB (or glTF Separate), Selected Objects, Custom Properties, Punctual Lights, Materials Export, +Y Up, Apply Modifiers as needed. Enable Draco if available and supported in your future loader. Disable GPU instancing if individual object extras are required. This fallback does not automatically cap lamps or create the manifest.

Official reference: https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html

Validation: Python syntax checked, not executed in Blender 5.3 here. Exporter validates the exported node metadata when run.
