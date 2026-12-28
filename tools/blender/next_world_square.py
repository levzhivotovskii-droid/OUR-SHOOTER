# NEXT WORLD — Main Square scene generator
# Run by GitHub Actions with Blender in background.
# Outputs an editable .blend scene and a game-ready .glb environment.

import bpy, math, os, random
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"assets","next-world","models")
os.makedirs(OUT,exist_ok=True)
random.seed(41)

def mat(name,color,metal=0,rough=.6,emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if emission:
        e=p.inputs.get("Emission Color") or p.inputs.get("Emission")
        if e: e.default_value=(*color,1)
        if p.inputs.get("Emission Strength"): p.inputs["Emission Strength"].default_value=emission
    return m
M={
"stone":mat("Plaza | honey limestone",(.64,.53,.38)),
"tile":mat("Plaza | pale sandstone",(.82,.73,.57)),
"tile2":mat("Plaza | rose sandstone",(.67,.48,.36)),
"cream":mat("Buildings | warm ivory",(.91,.78,.57)),
"teal":mat("Buildings | deep sea teal",(.035,.22,.23)),
"mint":mat("Buildings | mint plaster",(.29,.57,.48)),
"roof":mat("Roofs | fired terracotta",(.48,.14,.08)),
"wood":mat("Joinery | dark oak",(.22,.105,.045)),
"wood2":mat("Joinery | honey oak",(.48,.25,.10)),
"metal":mat("Details | aged brass",(.68,.42,.14),.72,.28),
"glass":mat("Windows | blue glass",(.08,.30,.40),.35,.18,.35),
"water":mat("Fountain | turquoise water",(.025,.36,.42),.2,.18),
"leaf":mat("Trees | emerald",(.07,.29,.13)),
"leaf2":mat("Trees | sunlit",(.25,.49,.19)),
"grass":mat("Planters | grass",(.20,.35,.13)),
"glow":mat("Lanterns | warm glow",(1,.52,.16),0,.22,2),
"white":mat("Signs | warm white",(.98,.89,.70)),
"coral":mat("Awnings | coral",(.72,.20,.13)),
"dark":mat("Signboards | dark green",(.025,.10,.10))
}
def finish(o,m=None,b=.035):
    if m:o.data.materials.append(m)
    if b and o.type=="MESH":
        mod=o.modifiers.new("Hand-finished bevel","BEVEL"); mod.width=b; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o
def cube(n,loc,scale,m,b=.035,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot)
    o=bpy.context.object;o.name=n;o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,b)
def cyl(n,loc,r,d,m,v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc)
    return finish(bpy.context.object,m,.025)
def uv(n,loc,scale,m,ico=False):
    if ico:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=loc)
    else:bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=loc)
    o=bpy.context.object;o.name=n;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,0)
def cone(n,loc,r1,r2,d,m):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1,radius2=r2,depth=d,location=loc)
    return finish(bpy.context.object,m,.02)
def rod(n,a,b,r,m):
    a=Vector(a);b=Vector(b);d=b-a
    o=cyl(n,(a+b)*.5,r,d.length,m,12);o.rotation_mode="QUATERNION";o.rotation_quaternion=d.to_track_quat("Z","Y")
    return o
def text(body,loc,size,m,rot=(math.pi/2,0,0)):
    c=bpy.data.curves.new("Raised shop lettering","FONT");c.body=body;c.size=size;c.extrude=.006
    o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o

def tree(x,y,s=1):
    cyl("Square tree trunk",(x,y,1.05*s),.20*s,2.1*s,M["wood"],12)
    for z,r in ((2.0,.76),(2.62,.65),(3.10,.46)):
        uv("Layered tree canopy",(x,y,z*s),(r*s,r*s*.9,r*s),M["leaf"] if z==2.62 else M["leaf2"],True)
    for i in range(5):
        a=i*math.tau/5
        uv("Leaf highlight",(x+math.cos(a)*.48*s,y+math.sin(a)*.48*s,2.65*s),(.20*s,.20*s,.22*s),M["leaf2"],True)

def lamp(x,y):
    cyl("Lamp pedestal",(x,y,.28),.23,.48,M["metal"],20)
    cyl("Lamp post",(x,y,1.95),.075,2.9,M["dark"],16)
    uv("Lantern glass",(x,y,3.55),(.24,.24,.31),M["glow"])
    cone("Lantern roof",(x,y,3.88),.38,.05,.35,M["dark"])

def shop(name,x,y,facade,sign,w=5.8):
    # All shop fronts face the central square at y=0.
    front=y-2.05 if y>0 else y+2.05
    cube(name+" | plaster shell",(x,y,1.72),(w,4.0,3.44),facade,.10)
    cube(name+" | terracotta roof cap",(x,y,3.52),(w+.28,4.25,.25),M["roof"],.05)
    cube(name+" | display window",(x,front,1.62),(w*.60,.09,1.42),M["glass"],.025)
    for dx in (-w*.20,0,w*.20):
        cube(name+" | window frame",(x+dx,front-.065,1.62),(.065,.07,1.48),M["metal"],.01)
    doorx=x+w*.36
    cube(name+" | oak door",(doorx,front-.05,1.25),(.68,.12,2.35),M["wood"],.035)
    uv(name+" | brass handle",(doorx-.20,front-.13,1.25),(.045,.04,.045),M["metal"])
    awny=front-(.34 if y>0 else -.34)
    cube(name+" | fabric awning",(x,awny,2.62),(w*.82,.82,.16),M["coral"],.035)
    for dx in (-w*.32,-w*.16,0,w*.16,w*.32):
        cube(name+" | awning stripe",(x+dx,awny,2.63),(.055,.84,.17),M["white"],.008)
    boardy=front-(.11 if y>0 else -.11)
    cube(name+" | hanging sign",(x,boardy,3.12),(w*.62,.12,.43),M["dark"],.035)
    text(sign,(x-w*.23,boardy-(.07 if y>0 else -.07),3.03),.26,M["white"])
    for dx in (-w*.25,w*.25):
        cube(name+" | upper window",(x+dx,front,3.15),(.72,.08,.42),M["glass"],.02)


def ornate_square_details():
    # A second art pass: architectural trim, readable storefronts, street life,
    # and small-scale details that make the plaza feel authored rather than block-built.
    for name,x,y,facade,sign,w in [
        ("Harbor Cafe",-8,13,M["teal"],"CAFE",5.8),
        ("Artisan Gallery",8,13,M["cream"],"GALLERY",5.8),
        ("Style Atelier",-13,0,M["coral"],"STYLE",5.8),
        ("Maker Workshop",13,0,M["mint"],"CREATE",5.8)]:
        front=y-2.055 if y>0 else y+2.055
        # Stone corner pilasters and continuous carved cornices.
        for dx in (-w*.49,w*.49):
            cube(name+" | carved corner pilaster",(x+dx,front-.10,1.82),(.22,.22,3.55),M["cream"],.035)
            cube(name+" | pilaster capital",(x+dx,front-.18,3.48),(.38,.28,.16),M["metal"],.025)
            cube(name+" | pilaster base",(x+dx,front-.18,.28),(.38,.28,.22),M["metal"],.025)
        cube(name+" | carved upper cornice",(x,front-.12,3.72),(w+.28,.28,.16),M["metal"],.035)
        cube(name+" | lower string course",(x,front-.13,2.88),(w+.12,.20,.10),M["cream"],.02)
        # Recessed display-window mullions and transom.
        for dx in (-w*.30,-w*.10,w*.10,w*.30):
            cube(name+" | window mullion",(x+dx,front-.12,1.62),(.055,.10,1.30),M["wood2"],.012)
        cube(name+" | window transom",(x,front-.13,2.05),(w*.60,.10,.065),M["metal"],.012)
        # A small illuminated lantern on either side of the entrance.
        for dx in (-w*.43,w*.43):
            cube(name+" | lantern bracket",(x+dx,front-.32,2.55),(.12,.42,.09),M["metal"],.02)
            uv(name+" | warm wall lantern",(x+dx,front-.47,2.34),(.13,.12,.19),M["glow"])
            cone(name+" | lantern cap",(x+dx,front-.47,2.55),.20,.04,.16,M["metal"])
        # Flower boxes under the broad display window.
        cube(name+" | window flower box",(x,front-.24,.82),(w*.57,.34,.22),M["wood"],.04)
        for i in range(9):
            fx=x-w*.25+i*w*.0625
            uv(name+" | window box foliage",(fx,front-.26,.99),(.17,.13,.12),M["leaf2"],True)
            if i%2==0: uv(name+" | window box blossom",(fx,front-.29,1.08),(.075,.075,.07),M["coral"])
        # Roofline brackets and small terracotta ridge caps.
        for dx in (-w*.36,-w*.18,0,w*.18,w*.36):
            cube(name+" | roof corbel",(x+dx,y,3.68),(.12,3.75,.12),M["metal"],.018)
    # Clock tower receives a proper base, corner stones, and four-sided clock detailing.
    for dx in (-1.82,1.82):
        cube("Clock tower | vertical limestone quoin",(dx,9.94,5.95),(.22,.20,7.65),M["metal"],.035)
        for z in (2.35,3.35,4.55,5.25,7.45):
            cube("Clock tower | quoin joint",(dx,9.81,z),(.32,.12,.075),M["cream"],.012)
    for z in (4.28,7.82):
        cube("Clock tower | wraparound moulding",(0,12,z),(4.38,4.32,.13),M["metal"],.025)
    # Side-facing clock makes the landmark readable from more approaches.
    cyl("Clock east bronze bezel",(1.68,12,6.0),.78,.14,M["metal"],48).rotation_euler[1]=math.pi/2
    cyl("Clock east ivory face",(1.77,12,6.0),.66,.07,M["white"],48).rotation_euler[1]=math.pi/2
    for i in range(12):
        a=i*math.tau/12
        uv("Clock east hour marker",(1.82,12+.53*math.sin(a),6+.53*math.cos(a)),(.025,.04,.04),M["dark"])
    # Radial paving medallion around the fountain and brass border lines.
    for radius in (4.05,4.22,6.15,6.28):
        bpy.ops.mesh.primitive_torus_add(major_radius=radius,minor_radius=.035,major_segments=96,minor_segments=8,location=(0,0,.105))
        finish(bpy.context.object,M["metal"],0)
    for x in (-16.35,16.35):
        cube("Square perimeter brass edging",(x,0,.08),(.10,32,.08),M["metal"],.015)
    for y in (-16.35,16.35):
        cube("Square perimeter brass edging",(0,y,.08),(32,.10,.08),M["metal"],.015)
    # Decorative bollards and chains guide the approaches without blocking movement.
    for x in (-4.2,4.2):
        for y in (-14,-11,-8,-5):
            cyl("Entry brass bollard",(x,y,.52),.13,.95,M["metal"],20)
            uv("Entry bollard cap",(x,y,1.02),(.17,.17,.12),M["glow"])
    # Extra planting beds with varied foliage and colorful seasonal flowers.
    for x,y in [(-14,-12),(14,-12),(-14,12),(14,12)]:
        cube("Corner garden stone curb",(x,y,.20),(3.1,2.0,.32),M["cream"],.10)
        cube("Corner garden soil",(x,y,.39),(2.82,1.72,.12),M["grass"],.04)
        for i in range(11):
            fx=x-1.15+i*.23
            uv("Corner garden shrub",(fx,y,.72),(.24,.25,.38),M["leaf"],True)
            if i%2==0:
                uv("Corner garden flower",(fx,y-.10,1.02),(.12,.12,.12),M["coral"])
    # Direction signs, street-name plaques, and a public notice board.
    cube("Wayfinding post",(0,-11,1.55),(.13,.13,2.8),M["metal"],.025)
    for z,label in ((2.48,"CAFE  →"),(1.95,"← GALLERY")):
        cube("Wayfinding enamel sign",(0,-11,z),(1.85,.13,.38),M["teal"],.045)
        text(label,(-.78,-11.09,z-.08),.18,M["white"])
    cube("Square notice board frame",(-10,10,1.75),(1.65,.18,2.15),M["wood"],.06)
    cube("Square notice board face",(-10,9.89,1.78),(1.38,.05,1.82),M["cream"],.025)
    text("TOWN\nNOTES",(-10.57,9.84,2.05),.22,M["dark"])
    # A little café terrace: round tables, stools, and parasols.
    for tx in (-10.5,-6.0):
        ty=8.5
        cyl("Cafe terrace table pedestal",(tx,ty,.62),.09,.95,M["metal"],16)
        cyl("Cafe terrace round tabletop",(tx,ty,1.12),.68,.13,M["wood2"],40)
        for a in range(4):
            ang=a*math.tau/4
            sx=tx+1.05*math.cos(ang); sy=ty+1.05*math.sin(ang)
            cyl("Cafe terrace stool seat",(sx,sy,.68),.30,.13,M["wood"],24)
            cyl("Cafe terrace stool leg",(sx,sy,.36),.055,.58,M["metal"],12)
        cyl("Cafe parasol pole",(tx,ty,2.05),.045,1.8,M["metal"],12)
        cone("Cafe parasol canopy",(tx,ty,2.92),1.05,.10,.62,M["coral"])
    # Small paving studs at the cardinal points of the plaza compass.
    for a in range(0,360,15):
        ang=math.radians(a)
        uv("Compass brass stud",(5.55*math.cos(ang),5.55*math.sin(ang),.12),(.055,.055,.045),M["metal"])

def main():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    # Large paved square, individually laid stone blocks.
    cube("Square foundation",(0,0,-.34),(34,34,.68),M["stone"],.20)
    for x in range(-16,17,2):
        for y in range(-16,17,2):
            cube("Individually beveled paving stone",(x,y,.025),(1.94,1.94,.075),M["tile2"] if (x+y)%6==0 else M["tile"],.018)
    # Concentric brass compass inlay.
    for i in range(32):
        a=i*math.tau/32
        o=cube("Compass radial brass inlay",(5.0*math.cos(a),5.0*math.sin(a),.075),(.075,.62,.025),M["metal"],.008)
        o.rotation_euler[2]=a
    # Monumental tiered fountain in the center.
    cyl("Fountain outer plinth",(0,0,.24),3.65,.35,M["cream"],64)
    cyl("Fountain brass rim",(0,0,.45),3.42,.12,M["metal"],64)
    cyl("Fountain turquoise basin",(0,0,.64),3.22,.34,M["water"],64)
    cyl("Fountain upper lip",(0,0,.84),3.30,.13,M["cream"],64)
    cyl("Fountain central column",(0,0,1.20),.55,.65,M["cream"],32)
    cyl("Fountain upper bowl",(0,0,1.63),1.38,.22,M["metal"],48)
    cyl("Upper bowl water",(0,0,1.76),1.20,.045,M["water"],48)
    cyl("Fountain crown",(0,0,2.05),.19,.52,M["cream"],24)
    uv("Fountain glowing jewel",(0,0,2.36),(.24,.24,.28),M["glow"])
    for i in range(8):
        a=i*math.tau/8
        uv("Fountain nozzle",(1.85*math.cos(a),1.85*math.sin(a),.94),(.10,.10,.22),M["water"])
    # Clock tower landmark at the north end.
    cube("Clock tower lower",(0,12,2.0),(4.1,4.0,4.0),M["cream"],.10)
    cube("Clock tower teal belt",(0,12,4.0),(4.25,4.15,.28),M["teal"],.04)
    cube("Clock tower upper",(0,12,6.0),(3.25,3.2,3.9),M["cream"],.08)
    cube("Clock tower cornice",(0,12,8.0),(3.7,3.65,.26),M["metal"],.04)
    cone("Clock tower terracotta spire",(0,12,9.12),2.15,.08,2.0,M["roof"])
    cyl("Clock bronze bezel",(0,9.98,6.0),.91,.16,M["metal"],48)
    cyl("Clock ivory face",(0,9.87,6.0),.77,.07,M["white"],48)
    for i in range(12):
        a=i*math.tau/12
        uv("Clock hour marker",(.63*math.sin(a),9.81,6+.63*math.cos(a)),(.045,.03,.045),M["dark"])
    cube("Clock minute hand",(0,9.78,6.23),(.045,.04,.46),M["dark"],.01)
    cube("Clock hour hand",(.16,9.76,6.0),(.34,.04,.05),M["dark"],.01,rot=(0,-.55,0))
    # Four distinct shops form a welcoming little town square.
    shop("Harbor Cafe",-8,13,M["teal"],"CAFE")
    shop("Artisan Gallery",8,13,M["cream"],"GALLERY")
    shop("Style Atelier",-13,0,M["coral"],"STYLE")
    shop("Maker Workshop",13,0,M["mint"],"CREATE")
    # Raised planters, ornamental trees and flower pots.
    for x,y in [(-11,-9),(11,-9),(-14,8),(14,8),(-6,-13),(6,-13)]:
        cube("Raised oak planter",(x,y,.25),(2.9,2.2,.42),M["wood"],.10)
        cube("Planter soil",(x,y,.48),(2.62,1.92,.12),M["grass"],.04)
        tree(x,y, .78 if abs(x)>12 else .88)
    for x,y in [(-8,-7),(8,-7),(-8,7),(8,7),(-15,-3),(15,-3),(0,-15)]:
        lamp(x,y)
    # Four timber benches, with slatted seats and backs.
    for x,y in [(-5,-5),(5,-5),(-5,5),(5,5)]:
        for z in (.48,.62):
            cube("Bench oak seat slat",(x,y,z),(2.0,.14,.09),M["wood2"],.025)
        for z in (.90,1.10,1.30):
            cube("Bench back slat",(x,y+.32,z),(2.0,.10,.12),M["wood"],.025)
        for dx in (-.78,.78):
            cube("Bench metal leg",(x+dx,y,.30),(.12,.48,.58),M["metal"],.025)
    # Flower pots at the main approaches.
    for x,y in [(-11,-5),(11,-5),(-11,5),(11,5)]:
        cyl("Terracotta flower pot",(x,y,.38),.38,.65,M["roof"],20)
        for i in range(7):
            a=i*math.tau/7
            uv("Coral flower",(x+.27*math.cos(a),y+.27*math.sin(a),.83),(.12,.12,.10),M["coral"])
    # Southern welcome arch and raised lettering.
    for x in (-3,3):
        cube("Welcome arch pillar",(x,-15,1.9),(.48,.58,3.8),M["cream"],.06)
    cube("Welcome arch lintel",(0,-15,3.85),(6.5,.65,.52),M["teal"],.07)
    text("NEXT WORLD",(-2.05,-15.36,3.76),.52,M["white"])
    # Second high-detail art pass: facade trim, terrace props, gardens, and inlays.\n    ornate_square_details()\n    # Soft studio daylight, orthographic hero camera and ambient world.
    world=bpy.context.scene.world
    world.use_nodes=True;world.node_tree.nodes["Background"].inputs["Color"].default_value=(.24,.32,.38,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.55
    bpy.ops.object.light_add(type="AREA",location=(0,-4,25))
    light=bpy.context.object;light.name="Main Square soft daylight";light.data.energy=4800;light.data.shape="DISK";light.data.size=16
    light.rotation_euler=(math.radians(22),0,math.radians(12))
    bpy.ops.object.camera_add(location=(26,-34,27))
    cam=bpy.context.object;cam.name="Main Square hero camera"
    direction=Vector((0,1,2.2))-cam.location;cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler();cam.data.lens=42
    scene=bpy.context.scene;scene.camera=cam
    scene.render.engine="BLENDER_EEVEE"  # Blender 5.0 apt build exposes this engine identifier
    scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG";scene.render.filepath="//next-world-main-square.png"
    scene.view_settings.view_transform="AgX"
    bpy.ops.object.select_all(action="SELECT")
    blend=os.path.join(OUT,"next-world-main-square.blend")
    glb=os.path.join(OUT,"next-world-main-square.glb")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.export_scene.gltf(filepath=glb,export_format="GLB",use_selection=True,export_apply=True,export_materials="EXPORT")
    print("NEXT WORLD MAIN SQUARE READY",blend,glb)
if __name__=="__main__": main()
