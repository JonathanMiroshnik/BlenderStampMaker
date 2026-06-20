# SVG to 3D Print Solid — Blender Add-on

A Blender add-on that imports an SVG, extrudes it with a solid base plate, and exports the result as an STL file ready for 3D printing. Designed for making custom stamps, embossing tools, logos, and similar flat-backed relief prints.

![Blender version](https://img.shields.io/badge/Blender-3.0%2B-orange)
![License](https://img.shields.io/badge/License-GPL%202.0-blue)

---

## Features

- **Import SVG** – Uses Blender's built-in SVG importer to bring vector artwork into the scene.
- **Extrude + Base Plate** – Converts curves into a solid mesh with a configurable extrusion height, line thickness, and a flat backing plate.
- **Export STL** – Saves the finished mesh as a binary STL file, ready for slicer software.
- **Full UI Panel** – All controls accessible from the 3D View sidebar under the **SVG2Print** tab.

---

## Installation

### Option A — Install from `.zip` (recommended)

A pre-packaged `BlenderStampMaker.zip` is included in the repository root.

1. In Blender, go to **Edit → Preferences → Add-ons**.
2. Click **Install…** and navigate to the downloaded `BlenderStampMaker.zip`.
3. Select the `.zip` file (do **not** extract it first — Blender handles it directly).
4. Enable the add-on by checking the box next to **"SVG to 3D Print Solid"** (listed under the *Import-Export* category).

### Option B — Manual installation

1. Clone the repository or download the source:
   ```
   git clone https://github.com/JonathanMiroshnik/BlenderStampMaker.git
   ```
2. In Blender, go to **Edit → Preferences → Add-ons**.
3. Click **Install…** and navigate to the add-on folder.
4. Select the `__init__.py` file.
5. Enable the add-on by checking the box next to **"SVG to 3D Print Solid"** (found under *Import-Export*).

---

## Workflow

Once enabled, a new panel appears in the **3D Viewport → Sidebar → SVG2Print** tab.  
Follow the four steps from top to bottom:

### 1. Import
Click **Select SVG** and choose an SVG file. The add-on imports the vector curves and stores references to them.

> Use simple, flat SVGs with filled paths for best results. Avoid heavily nested groups or unsupported SVG features.

### 2. Settings

| Parameter      | Default | Description |
|----------------|---------|-------------|
| **Height**     | 0.01    | Extrusion height of the SVG relief (the "bump" height). |
| **Line Thick** | 0.001   | Additional thickness applied to thin strokes so they print reliably. |
| **Base**       | 0.002   | Thickness of the flat base plate underneath the SVG. |
| **Margin**     | 0.002   | Extra margin around the bounding box of the SVG for the base plate. |

All values are in Blender scene units (typically metres — adjust for millimetres by using 0.001 scale, or work in millimetre scene units).

### 3. Build
Press **Extrude + Base** to:
1. Convert all imported curves into a single mesh.
2. Apply a **Solidify** modifier for the extrusion height.
3. Apply a **Solidify** modifier for the line thickness.
4. Create a flat rectangular base plate that slightly overlaps into the extruded SVG.
5. Apply a **Boolean union** modifier to mathematically fuse the SVG relief and base plate into one watertight solid named `SVG_Final`.

> The overlap ensures the Boolean operation has intersecting geometry everywhere — the stamp relief sinks ~10% into the base plate thickness, guaranteeing a complete fusion with no internal gap or seam.

The viewport automatically frames the result.

### 4. Export
Set the **STL Path** (leave as `//` to export next to the current `.blend` file).  
Click **Export STL** to write a binary STL file.

> The export button is only enabled when a valid model exists in the scene.

---

## Example Uses

- Custom rubber stamps (design your logo in Inkscape/Illustrator, extrude with a base).
- Embossing / debossing dies.
- Decorative relief panels.
- Nameplates and signage.

---

## Parameters in Detail

**Height** – Controls how far the SVG shape protrudes from the base. For a shallow stamp (e.g. rubber), use values like `0.002`–`0.005`. For bolder relief, increase to `0.02` or more.

**Line Thick** – Adds bulk to thin lines so they don't disappear after solidify. If your SVG has hairline strokes, increase this value. If your SVG uses thick filled shapes, set it close to `0.0`.

**Base** – The thickness of the flat slab beneath the relief. A thicker base makes the print more rigid.

**Margin** – Extra space around the SVG edges. Helps prevent the base from cutting off parts of the design.

---

## Notes

- The add-on requires Blender **3.0.0** or newer.
- SVG import relies on Blender's built-in `bpy.ops.import_curve.svg()` – complex SVGs (gradients, raster images, unsupported tags) may import partially or fail.
- After building, the resulting mesh (`SVG_Final`) can be further edited or sculpted in Blender before exporting.
- The add-on operates entirely within Blender's object mode; no edit-mode manipulation is required.

---

## License

This project is licensed under the **GNU General Public License v2** (see the header in `__init__.py`).

Copyright © Jonathan Miroshnik

---

## Contributing

Pull requests and issues are welcome. Feel free to open a GitHub issue for feature requests or bug reports.
