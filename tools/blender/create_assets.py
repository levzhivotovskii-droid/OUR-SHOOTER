# OUR SHOOTER — Blender asset generator
# Run in Blender 4.x: blender --background --python tools/blender/create_assets.py
# Exports a stylized, fictional game character and six abstract sci-fi props as GLB.
# These are original low-poly game assets, not functional or realistic weapon designs.

import bpy, math, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models")
os.makedirs(OUT, exist_ok=True)

def mat(name, color, metallic=0.0, roughness=0.55, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    if emission:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emission
    return m

ARMOR = mat("Armor | graphite", (0.055,0.075,0.09), .55)
DARK = mat("Soft polymer", (0.018,0.025,0.032), .1)
FABRIC = mat("Uniform | deep teal", (0.035,0.13,0.14), .05)
METAL = mat("Brushed titanium", (.28,.34,.36), .8)
GLOW = mat("Signal cyan", (.02,.72,.88), .35, .25, 1.8)
ORANGE = mat("Safety orange", (.95,.28,.045), .15)
VISOR = mat("Visor glass", (.008,.10,.15), .7, .12, .5)

def finish(obj, material, bevel=0):
    obj.data.materials.append(material)
    if bevel and obj.type == "MESH":
        mod = obj.modifiers.new("Soft machined edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def cube(name, loc, scale, material, bevel=.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o,material,bevel)

def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o,material)

def cyl(name, loc, radius, depth, material, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=depth, location=loc, rotation=rotation)
    return finish(bpy.context.object,material,.025)

def clear_scene():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)

def build_agent():
    clear_scene()
    # Feet, articulated legs and torso
    for s in (-1,1):
        cube("Boot", (s*.19,0,.16), (.30,.48,.25), DARK)
        cube("Shin armor", (s*.19,0,.52), (.28,.34,.55), ARMOR)
        cube("Knee pad", (s*.19,-.19,.82), (.30,.16,.22), ORANGE,.04)
        cube("Thigh", (s*.19,0,1.12), (.34,.38,.55), FABRIC)
    cube("Waist rig",(0,0,1.42),(.72,.42,.24),DARK)
    cube("Chest armor",(0,0,1.82),(.92,.48,.72),ARMOR,.12)
    cube("Chest plate",(0,-.255,1.88),(.62,.055,.40),FABRIC,.04)
    cube("Core light",(0,-.292,1.90),(.20,.025,.07),GLOW,.015)
    for s in (-1,1):
        uv("Shoulder shell",(s*.55,0,2.08),(.27,.29,.26),METAL)
        cube("Upper arm",(s*.66,0,1.78),(.25,.30,.48),FABRIC)
        uv("Elbow",(s*.66,-.01,1.53),(.16,.18,.16),ARMOR)
        cube("Forearm guard",(s*.66,-.04,1.34),(.24,.30,.35),ARMOR)
        uv("Glove",(s*.66,-.03,1.12),(.15,.16,.17),DARK)
    # Backpack and helmet
    cube("Backpack",(0,.31,1.90),(.56,.30,.68),DARK,.09)
    cube("Pack beacon",(0,.48,2.05),(.18,.04,.22),GLOW,.025)
    uv("Helmet",(0,0,2.48),(.34,.32,.39),ARMOR)
    cube("Visor",(0,-.292,2.48),(.48,.07,.17),VISOR,.055)
    cube("Helmet stripe",(0,-.335,2.69),(.08,.025,.13),ORANGE,.01)
    # Side pouches and shoulder markings
    for s in (-1,1):
        cube("Utility pouch",(s*.43,-.12,1.48),(.18,.22,.24),DARK)
        cube("Shoulder ID",(s*.56,-.19,2.13),(.10,.025,.10),GLOW,.01)
    # Apply origin centered on feet
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    export_selected(os.path.join(OUT,"our-shooter-agent.glb"))

def build_prop(name, accent, body):
    clear_scene()
    # Abstract, clearly fictional energy-tool silhouette with no functional internals.
    cube(name+" | main shell",(0,0,0), (1.45,.30,.34), body,.12)
    cube(name+" | luminous spine",(-.02,-.17,.08),(.72,.025,.055),accent,.018)
    cube(name+" | top module",(.20,.02,.23),(.38,.25,.16),METAL,.05)
    cube(name+" | rear grip",(-.43,0,-.29),(.27,.28,.52),DARK,.07)
    cube(name+" | front shroud",(.55,0,-.02),(.34,.38,.42),body,.09)
    cyl(name+" | side dial",(.08,-.19,-.02),.105,.06,accent,(math.pi/2,0,0))
    cube(name+" | side panel",(-.30,-.18,.02),(.24,.035,.13),ORANGE,.025)
    # Small floating display tab adds a distinct game-art language.
    cube(name+" | hologram tab",(.22,-.02,.36),(.20,.035,.035),accent,.01)
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    export_selected(os.path.join(OUT,name.lower().replace(" ","-")+".glb"))

def export_selected(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                              use_selection=True, export_apply=True,
                              export_materials="EXPORT")
    print("Exported:",path)

def main():
    build_agent()
    designs = [
        ("Vanguard AR-4", GLOW, ARMOR),
        ("Falcon SMG", ORANGE, DARK),
        ("Mammoth 12", ORANGE, FABRIC),
        ("Spectre DMR", GLOW, METAL),
        ("Raven Sidearm", GLOW, DARK),
        ("Ember Carbine", ORANGE, ARMOR),
    ]
    for item in designs:
        build_prop(*item)
    print("OUR SHOOTER assets generated in", OUT)

if __name__ == "__main__":
    main()
