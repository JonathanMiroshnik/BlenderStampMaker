# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 2
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
# ##### END GPL LICENSE BLOCK #####

# <pep8 compliant>

bl_info = {
    "name": "SVG to 3D Print Solid",
    "author": "Jonathan",
    "version": (1, 1, 0),
    "blender": (3, 0, 0),
    "location": "3D View > Sidebar > SVG2Print",
    "description": "Import SVG, extrude with base plate, export as STL for 3D printing",
    "support": 'COMMUNITY',
    "category": "Import-Export",
}

import bpy
import os
from bpy.types import Panel, PropertyGroup, Operator
from bpy.props import FloatProperty, StringProperty, PointerProperty
from bpy_extras.io_utils import ImportHelper
from mathutils import Vector


class SVG_Settings(PropertyGroup):
    extrude_height: FloatProperty(
        name="Height", description="Extrusion height",
        default=0.01, min=0.001, max=10.0, precision=4,
        subtype='DISTANCE', unit='LENGTH')
    line_thickness: FloatProperty(
        name="Line Thick", description="Thickness of the SVG strokes",
        default=0.001, min=0.0001, max=0.05, precision=4,
        subtype='DISTANCE', unit='LENGTH')
    base_thickness: FloatProperty(
        name="Base", description="Base plate thickness",
        default=0.002, min=0.0005, max=1.0, precision=4,
        subtype='DISTANCE', unit='LENGTH')
    base_margin: FloatProperty(
        name="Margin", description="Base margin around SVG",
        default=0.002, min=0.0, max=1.0, precision=4,
        subtype='DISTANCE', unit='LENGTH')
    export_path: StringProperty(
        name="STL Path", description="Output file path",
        default="//", maxlen=1024, subtype='FILE_PATH')


class SVG_PT_panel(Panel):
    bl_label = "SVG to 3D Print"
    bl_idname = "SVG_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "SVG2Print"

    def draw(self, context):
        s = context.scene.svg_settings
        lay = self.layout

        b = lay.box()
        b.label(text="1. Import")
        b.operator("svg.import_file", text="Select SVG", icon='FILE_FOLDER')

        lay.separator()

        b = lay.box()
        b.label(text="2. Settings")
        b.prop(s, "extrude_height")
        b.prop(s, "line_thickness")
        b.prop(s, "base_thickness")
        b.prop(s, "base_margin")

        lay.separator()

        b = lay.box()
        b.label(text="3. Build")
        r = b.row()
        r.scale_y = 1.5
        r.operator("svg.extrude_base", text="Extrude + Base", icon='MOD_SOLIDIFY')

        lay.separator()

        b = lay.box()
        b.label(text="4. Export")
        b.prop(s, "export_path")
        r = b.row()
        r.scale_y = 1.5
        r.operator("svg.export_stl", text="Export STL", icon='EXPORT')


class SVG_OT_import(Operator, ImportHelper):
    bl_idname = "svg.import_file"
    bl_label = "Import SVG"
    bl_options = {'REGISTER', 'UNDO'}
    filename_ext = ".svg"
    filter_glob: StringProperty(default="*.svg", options={'HIDDEN'})

    def execute(self, ctx):
        if not self.filepath:
            self.report({'ERROR'}, "No file")
            return {'CANCELLED'}
        r = bpy.ops.import_curve.svg(filepath=self.filepath)
        if 'CANCELLED' in r:
            self.report({'ERROR'}, "Import failed")
            return {'CANCELLED'}
        objs = []
        cname = os.path.basename(self.filepath)
        if cname in bpy.data.collections:
            objs = [o for o in bpy.data.collections[cname].objects if o.type == 'CURVE']
        if not objs:
            self.report({'WARNING'}, "No curves found")
            return {'CANCELLED'}
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        ctx.scene["svg_names"] = [o.name for o in objs]
        ctx.scene["svg_main"] = objs[0].name
        self.report({'INFO'}, f"Imported {len(objs)} curve(s)")
        return {'FINISHED'}


class SVG_OT_extrude(Operator):
    bl_idname = "svg.extrude_base"
    bl_label = "Extrude + Base"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, ctx):
        n = ctx.scene.get("svg_main")
        return bool(n and n in bpy.data.objects)

    def execute(self, ctx):
        s = ctx.scene
        setts = s.svg_settings
        names = s.get("svg_names", [])
        objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects and bpy.data.objects[n].type == 'CURVE']
        if not objs:
            self.report({'ERROR'}, "No curves. Import an SVG first.")
            return {'CANCELLED'}
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            if o.name not in ctx.view_layer.objects:
                ctx.scene.collection.objects.link(o)
            o.data.dimensions = '2D'
            o.data.fill_mode = 'BOTH'
            o.select_set(True)
        ctx.view_layer.objects.active = objs[0]
        if ctx.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        if len(objs) > 1:
            bpy.ops.object.join()
        bpy.ops.object.convert(target='MESH')
        m = ctx.view_layer.objects.active

        # Solidify for extrusion height
        mod = m.modifiers.new(name="Height", type='SOLIDIFY')
        mod.thickness = setts.extrude_height
        mod.offset = 0.0
        mod.use_rim = True
        bpy.ops.object.modifier_apply(modifier=mod.name)

        # Solidify for line thickness (adds bulk to thin lines)
        mod2 = m.modifiers.new(name="Thick", type='SOLIDIFY')
        mod2.thickness = setts.line_thickness
        mod2.offset = 0.0
        mod2.use_rim = True
        bpy.ops.object.modifier_apply(modifier=mod2.name)

        bb = [m.matrix_world @ Vector(c) for c in m.bound_box]
        mx = min(c.x for c in bb)
        my = min(c.y for c in bb)
        Mx = max(c.x for c in bb)
        My = max(c.y for c in bb)
        mz = min(c.z for c in bb)
        mar = setts.base_margin
        bx = mx - mar
        by = my - mar
        bw = (Mx - mx) + 2 * mar
        bd = (My - my) + 2 * mar
        # Raise the base so it overlaps into the extruded SVG.
        # The top of the base sits just above mz, making the stamp
        # sink into the base so the Boolean union fuses them completely.
        overlap = setts.base_thickness * 0.1  # 10% overlap into the SVG
        bz = mz - setts.base_thickness + overlap
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(bx + bw / 2, by + bd / 2, bz + setts.base_thickness / 2))
        bo = ctx.view_layer.objects.active
        bo.name = "Base"
        bo.scale = (bw, bd, setts.base_thickness)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bpy.ops.object.select_all(action='DESELECT')
        m.select_set(True)
        bo.select_set(True)
        ctx.view_layer.objects.active = m
        # Apply a Boolean union modifier to mathematically fuse the
        # SVG mesh and base plate into a single watertight solid.
        bool_mod = m.modifiers.new(name="Union", type='BOOLEAN')
        bool_mod.operation = 'UNION'
        bool_mod.object = bo
        bpy.ops.object.modifier_apply(modifier=bool_mod.name)
        # Remove the now-redundant base object
        bpy.data.objects.remove(bo, do_unlink=True)
        f = m
        f.name = "SVG_Final"
        f.data.name = "SVG_Final_Mesh"
        if f.data.has_custom_normals:
            f.data.calc_normals_split()
        f.data.validate()
        bpy.ops.object.select_all(action='DESELECT')
        f.select_set(True)
        ctx.view_layer.objects.active = f
        s["svg_main"] = f.name
        s["svg_names"] = [f.name]
        try:
            for a in ctx.screen.areas:
                if a.type == 'VIEW_3D':
                    o = ctx.copy()
                    o['area'] = a
                    bpy.ops.view3d.view_all(o)
                    break
        except:
            pass
        self.report({'INFO'}, f"Created {f.name}")
        return {'FINISHED'}


class SVG_OT_export(Operator):
    bl_idname = "svg.export_stl"
    bl_label = "Export STL"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, ctx):
        n = ctx.scene.get("svg_main")
        return bool(n and n in bpy.data.objects)

    def execute(self, ctx):
        s = ctx.scene
        n = s.get("svg_main")
        if not n or n not in bpy.data.objects:
            self.report({'ERROR'}, "No model to export")
            return {'CANCELLED'}
        obj = bpy.data.objects[n]
        if obj.type != 'MESH':
            self.report({'ERROR'}, "Not a mesh")
            return {'CANCELLED'}
        p = s.svg_settings.export_path
        if not p or p == "//":
            d = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser("~")
            p = os.path.join(d, "svg_output.stl")
        elif p.startswith("//"):
            d = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser("~")
            p = os.path.join(d, p[2:])
        if not p.lower().endswith(".stl"):
            p += ".stl"
        d = os.path.dirname(p)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        ctx.view_layer.objects.active = obj
        bpy.ops.export_mesh.stl(
            filepath=p, use_selection=True,
            global_scale=1, use_scene_unit=True,
            ascii=False, use_mesh_modifiers=True)
        self.report({'INFO'}, f"Exported to {p}")
        return {'FINISHED'}


classes = [SVG_Settings, SVG_PT_panel, SVG_OT_import, SVG_OT_extrude, SVG_OT_export]


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.svg_settings = PointerProperty(type=SVG_Settings)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    del bpy.types.Scene.svg_settings


if __name__ == "__main__":
    register()
