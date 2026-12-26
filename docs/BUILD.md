# Rebuilding the stand

For printing, use the [B11 ZIP](../B11/B11_SM-X205.zip) directly. For CAD work, clone the repository. B11 resolves earlier revisions by their relative paths.

## Run the checks

Python 3.12 and the standard library are enough to check the published files.

```sh
python3 tools/check.py
```

This checks local Markdown links, the package contents, STL dimensions against the BOM, 3MF object names, the two-part upgrade and the six full plates. It does not import CAD or simulate a print.

## Rebuild B11

The working environment used for B11 is Linux with CPython 3.12. Run the following in a clean checkout. Rebuilding replaces the B11 exports and check reports. The pipeline runs locally without connecting to a printer.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py
python tools/check.py
```

To test all 44 steps in Chromium as part of the build, install Playwright and pass the Python interpreter that has it installed.

```sh
python -m pip install playwright
python -m playwright install chromium
python tools/build.py --browser "$(command -v python)"
python tools/screenshot.py
```

Use the `CHROMIUM_PATH` environment variable to point to a compatible system browser. The UI test exercises the camera, playback, keyboard shortcuts, progress and mobile view. Without `--browser`, the last UI report is retained. The renderer for the parts list uses VTK offscreen rendering. On Linux systems without offscreen support, use a display or Xvfb.

| Source | Role |
| --- | --- |
| [geometry.py](../B11/geometry.py) | Builds the two changed solids, exports print-oriented STLs and records dimensions |
| [fit.py](../B11/fit.py) | Checks entry, stops, travel, tilt and rotation with the tablet surrogate |
| [release.py](../B11/release.py) | Creates the STEP assembly, reads it back and validates the 3MF meshes |
| [publish.py](../B11/publish.py) | Changes the assembly sequence, checks insertion paths and builds the offline guide |
| [package.py](../B11/package.py) | Bundles print geometry, CAD, BOM, instructions and validation results |

The carriage constants `BACK` and `SIDE` are dimensions in millimetres. If you change them, revisit the clearance assertions and the matching post grooves. Preserve the baseline parts in [B10/cache](../B10/cache) and [B10/reprint](../B10/reprint). Those files are inputs to B11. The source of the earlier solids is documented in [B10 development notes](../B10/DEVELOPMENT.md).

## Render the gallery

With the CAD environment active, export the meshes and render the three views with Blender 5.x. The tablet display is a procedural material. The tablet, screen and camera are excluded from the print kit.

```sh
python tools/scene.py
blender -b --factory-startup --python-exit-code 1 -P "$PWD/tools/render.py"
```

The images go to [docs/images](images). The optional Blender step does not modify the B11 solids.
