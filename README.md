# FLP V3 — Reference-inspired Florida holiday
Extract into a new folder, open in VS Code, then in Blender open saved main.py in Scripting and Run Script (Alt+P). Use a clean General scene; delete default objects. Numpad 0, F12. For GLB/glTF open export_web.py instead. It builds all modes by default; set REBUILD_ALL=False to export existing manually edited tagged objects. PREPARE_ONLY=True prepares selection. Save your blend first: curve conversion changes the scene. Enable custom properties and punctual lights in manual export. Product specifications in products.py are supplied catalog data, not independently verified. Product geometry is illustrative. 15 mini strings are modeled as 51 LEDs each, nominal 4-inch pitch; actual wrap distance varies. Six bursts have 140 LEDs each; twinkle is metadata only. GLB does not carry Cycles, sky, or bloom. No JavaScript. Runtime not tested here. Legacy V2 helper modules retained for compatibility; use the V3 entrypoints only.


V4 corrected notes
------------------
This corrected package adjusts the scene according to review notes:
- driveway pavers kept unchanged
- right-side border lights moved closer to the garden-bed/path edge
- porch obstruction removed / entry landing flattened
- palm and bush lighting strengthened
- decorative burst lights enlarged and brightened
- palm frond mini-light strings added for a more noticeable Florida look
- wreath made fuller and more realistic
- roof material adjusted to read more like shingles than pavers

V5 corrections: removes untouched startup cube and extra entry pier; actual pavement borders and mulch perimeter replace arbitrary lawn lines. Warm-white trunk spiral and green frond strings follow the generated palms. Palm groups are individually tagged. Existing paving geometry and materials unchanged. Use a NEW General file, open V5 main.py, run. No Blender runtime test performed.
