# pbl — Volt Vision

Blender-based 3D campus simulation and solar management render pipeline.

## Screenshots

### Angled campus preview
![Angled campus preview](main_render/renders/angled_campus_preview.png)

### Top-down view
![Top-down campus view](main_render/renders/test_top_down_f2400.png)

## About

Volt Vision is a campus energy simulation rendered in Blender. It models solar power flow across a campus layout, with day/night scenarios, surplus/deficit visualization, and hardware upgrade states.

## Features

- Campus scene modeling in Blender (`.blend`)
- Solar management scenarios (sufficiency, deficit, surplus, night shed)
- Top-down and angled camera views
- Render animation pipeline (`render_volt_vision_animation.py`, `create_volt_vision_video.py`)
- Scene upgrade utilities (hardware units, trees, UI cards)

## Project Structure

```
pbl/
├── solar_management.blend          # Main Blender scene
├── solar_management_1080p.mp4      # Rendered video
├── render_all_scenarios.py         # Render all scenario views
├── render_volt_vision_animation.py # Animation render
├── create_volt_vision_video.py     # Video assembly
├── render_presentation_views.py    # Presentation stills
├── beautify_scene.py               # Scene cleanup
├── volt_vision_blender/            # Blender Python module
│   ├── render_solar_management.py
│   ├── render_stills.py
│   ├── volt_vision_scene.py
│   └── ...
├── main_render/renders/            # Render outputs
│   ├── angled_campus_preview.png
│   └── test_top_down_f2400.png
└── RENDER_RESUME.md                # Render resume notes
```

## Requirements

- Blender, run headless (`blender --background`). The scripts set the render engine to `"BLENDER_EEVEE"`, an enum value that exists in Blender 4.1 and earlier and in 5.0 and later (4.2-4.4 name it `BLENDER_EEVEE_NEXT`). Use 5.x or 4.1 or earlier; the exact version was not recorded.
- `ffmpeg` on `PATH` (frame sequences are encoded to MP4 with libx264).
- System Python 3 with `Pillow` and `numpy` for `create_volt_vision_video.py` (`pip install Pillow numpy`). Blender's bundled Python does not need them.

## How to run

Run from the repository root; output paths such as `renders/` are relative to it.

1. Build the scene (writes `VoltVision_v2_WORKING.blend`):
   `blender --background --python build_volt_vision_v2.py`
2. Optional scene upgrades, applied to the built or backup `.blend`: `beautify_scene.py`, `upgrade_hardware_units.py`, `replace_control_units.py`, `enable_power_flow_animation.py`.
3. Render stills for all scenarios and both cameras:
   `blender --background VoltVision_v2_WORKING.blend --python render_all_scenarios.py`
   or `... --python render_presentation_views.py -- all` (`-- test` for a quick check).
4. Render the animation frames and encode the MP4 (resumes by skipping existing frames):
   `blender --background VoltVision_v2_WORKING.blend --python render_volt_vision_animation.py -- 1hr`
5. Assemble the presentation video from the stills (system Python, not Blender):
   `python3 create_volt_vision_video.py`

`upgrade_main_render_hardware.py` reads `PBL_PROJECT_ROOT` and `main_render/blender_steps/_common.py` reads `PBL_MAIN_RENDER_ROOT`; both default to the script's own location. See `RENDER_RESUME.md` for resuming interrupted renders.

## License

MIT
