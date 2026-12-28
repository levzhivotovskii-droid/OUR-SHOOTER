# NEXT WORLD — original stylized 3D asset pack
# Built with Blender's Python API; exports independent GLB models.
# Run: blender --background --python tools/blender/next_world_assets.py

import bpy, math, os, random
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "next-world", "models")
os.makedirs(OUT, exist_ok=True)
random.seed(27)

def material(name, color, metallic=0.0, rough=.62, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emission:
        socket = p.inputs.get("Emission Color") or p.inputs.get("Emission")
        if socket: socket.default_value = (*color, 1)
        strength = p.inputs.get("Emission Strength")
        if strength: strength.default_value = emission
    return m

# Warm, readable colors; each object is deliberately original and game-ready.
M = {
 "skin": material("Hero | warm skin", (.73,.43,.27)),
 "hair": material("Hero | chestnut hair", (.12,.047,.025)),
 "jacket": material("Hero | deep ocean jacket", (.045,.22,.28)),
 "jacket2": material("Hero | jacket panels", (.08,.36,.39)),
 "pants": material("Hero | sand trousers", (.49,.32,.17)),
 "boots": material("Hero | leather boots", (.12,.065,.035)),
 "gold": material("Warm brass", (.92,.55,.16), .72, .29),
 "cream": material("Warm cream", (.96,.83,.59)),
 "mint": material("Mint glow", (.17,.88,.68), .25, .24, 1.8),
 "blue": material("Sky glass", (.12,.53,.74), .25, .22, .7),
 "wood": material("Honey timber", (.36,.16,.065)),
 "wood2": material("Timber edge", (.60,.31,.11)),
 "plaster": material("Cottage plaster", (.89,.72,.48)),
 "roof": material("Terracotta roof", (.48,.12,.075)),
 "rooflight": material("Roof highlight", (.79,.28,.12)),
 "stone": material("Portal stone", (.35,.43,.42), .12, .84),
 "stone2": material("Stone highlights", (.58,.66,.59), .12, .8),
 "grass": material("Island grass", (.22,.48,.22)),
 "grass2": material("Fresh grass", (.48,.69,.27)),
 "rock": material("Floating island rock", (.20,.25,.28), .05, .9),
 "rock2": material("Rock facets", (.32,.38,.38), .08, .84),
 "leaf": material("Emerald leaves", (.10,.36,.19)),
 "leaf2": material("Sunlit leaves", (.29,.56,.23)),
 "flower": material("Tiny flowers", (1.0,.62,.20)),
 "canvas": material("Airship canvas", (.93,.57,.20), .05, .7),
 "dark": material("Dark accents", (.055,.09,.10), .4, .36),
 "window": material("Glowing window", (.44,.85,.98), .1, .2, 1.2),
}

def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

def finish(obj, mat, bevel=0, smooth=False):
    if mat: obj.data.materials.append(mat)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    if bevel and obj.type == "MESH":
        b=obj.modifiers.new("Hand-finished rounded edges","BEVEL")
        b.width=bevel; b.segments=3
        obj.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return obj

def cube(name, loc, scale, mat, bevel=.04, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o,mat,bevel)

def uv(name, loc, scale, mat, ico=False):
    if ico:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=loc)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o,mat,0,not ico)

def cylinder(name, loc, radius, depth, mat, vertices=16, rot=(0,0,0), bevel=.025):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object,mat,bevel)

def cone(name, loc, r1, r2, depth, mat, vertices=12, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object,mat,.018)

def rod(name, a, b, radius, mat, vertices=12):
    a=Vector(a); b=Vector(b); d=b-a
    o=cylinder(name,(a+b)*.5,radius,d.length,mat,vertices,bevel=0)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y")
    return o

def curve_line(name, points, radius, mat, cyclic=False):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.resolution_u=16
    c.bevel_depth=radius; c.bevel_resolution=4
    s=c.splines.new("POLY"); s.points.add(len(points)-1)
    for p,co in zip(s.points,points): p.co=(*co,1)
    s.use_cyclic_u=cyclic
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o

def mesh(name, verts, faces, mat, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o

def export_glb(filename):
    bpy.ops.object.select_all(action="SELECT")
    # Keep an editable native Blender project beside every game-ready GLB.
    blend_path=os.path.join(OUT,filename.replace(".glb",".blend"))
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,filename), export_format="GLB",
                              use_selection=True, export_apply=True, export_materials="EXPORT")
    print("NEXT WORLD exported:",filename,"and",os.path.basename(blend_path))

def hero():
    clear()
    # Proportioned, friendly explorer: large readable head, layered clothes and travel gear.
    # Feet sit on z=0; height approximately 2.85 m.
    for s in (-1,1):
        cube("Trail boot",(s*.19,-.035,.16),(.34,.50,.28),M["boots"],.085)
        cube("Boot toe cap",(s*.19,-.285,.19),(.29,.07,.12),M["wood2"],.035)
        cube("Trousers | lower leg",(s*.19,0,.53),(.29,.34,.58),M["pants"],.075)
        cube("Trousers | upper leg",(s*.19,0,.94),(.35,.38,.48),M["pants"],.08)
        cube("Knee patch",(s*.19,-.205,.79),(.19,.035,.16),M["wood2"],.025)
    cube("Belt",(0,0,1.20),(.78,.43,.17),M["wood"],.045)
    cube("Belt buckle",(0,-.238,1.20),(.17,.035,.12),M["gold"],.02)
    cube("Explorer jacket",(0,0,1.62),(.86,.48,.78),M["jacket"],.13)
    cube("Jacket front",(0,-.25,1.62),(.58,.035,.59),M["jacket2"],.07)
    cube("Zipper",(0,-.277,1.62),(.025,.025,.55),M["gold"],.01)
    for z in (1.42,1.58,1.74,1.90):
        uv("Zipper stud",(0,-.30,z),(.028,.018,.028),M["cream"])
    # Collar and scarf are separate sculptural layers.
    cube("Raised collar",(0,-.16,2.03),(.58,.28,.16),M["cream"],.05)
    cube("Adventure scarf",(0,-.31,1.94),(.36,.10,.18),M["gold"],.045)
    cube("Scarf tail",( .24,-.30,1.79),(.12,.10,.31),M["gold"],.045,rot=(0,-.24,-.08))
    # Sleeves, cuffs and gloves
    for s in (-1,1):
        sleeve=cube("Jacket sleeve",(s*.55,0,1.65),(.29,.34,.60),M["jacket"],.105,rot=(0,0,s*.10))
        uv("Shoulder seam",(s*.55,-.18,1.91),(.18,.06,.12),M["jacket2"])
        cube("Cuff",(s*.56,-.01,1.37),(.30,.36,.13),M["gold"],.035)
        uv("Hand",(s*.56,-.015,1.22),(.14,.15,.16),M["skin"])
        cube("Wrist strap",(s*.56,-.17,1.37),(.22,.035,.07),M["dark"],.02)
    # Backpack, rolled blanket, side canteen and buckles
    cube("Travel backpack",(0,.32,1.70),(.58,.32,.72),M["wood"],.11)
    cube("Backpack flap",(0,.51,1.87),(.50,.055,.25),M["wood2"],.05)
    cube("Backpack pocket",(0,.52,1.57),(.34,.06,.26),M["wood2"],.035)
    for s in (-1,1):
        rod("Backpack strap",(s*.27,.20,1.98),(s*.31,-.23,1.34),.045,M["gold"])
        cube("Backpack side pouch",(s*.34,.28,1.62),(.16,.22,.27),M["dark"],.045)
    uv("Rolled bedroll",(0,.47,2.10),(.29,.16,.13),M["jacket2"])
    cylinder("Canteen",( .47,.08,1.43),.105,.28,M["blue"],12,rot=(0,math.pi/2,0))
    # Head, ears, hair cap and friendly face
    uv("Explorer head",(0,-.015,2.35),(.34,.31,.39),M["skin"])
    uv("Hair cap",(0,.02,2.60),(.355,.32,.22),M["hair"])
    uv("Left hair lock",(-.27,-.11,2.47),(.12,.22,.20),M["hair"])
    uv("Right hair lock",(.27,-.11,2.48),(.12,.22,.19),M["hair"])
    for s in (-1,1):
        uv("Ear",(s*.335,-.015,2.34),(.075,.09,.11),M["skin"])
        uv("Eye",(s*.12,-.307,2.39),(.038,.025,.052),M["dark"])
        uv("Eye shine",(s*.12,-.329,2.41),(.012,.008,.015),M["cream"])
    # Subtle smile, tiny curved line.
    curve_line("Friendly smile",[(-.065,-.313,2.27),(0,-.325,2.25),(.065,-.313,2.27)],.012,M["hair"])
    # Explorer cap with stitched bill and badge
    uv("Soft explorer cap",(0,-.02,2.66),(.37,.34,.12),M["jacket2"])
    cube("Cap badge",(0,-.344,2.66),(.12,.025,.09),M["gold"],.025)
    uv("Badge jewel",(0,-.365,2.66),(.025,.012,.025),M["mint"])
    export_glb("next-world-explorer.glb")

def cottage():
    clear()
    # Main plaster volume and timber frame
    cube("Stone foundation",(0,0,.22),(5.4,4.2,.44),M["stone"],.12)
    cube("Cottage walls",(0,0,1.75),(5.0,3.8,2.75),M["plaster"],.06)
    # Timber corner posts, sill and upper beams
    for x in (-2.32,2.32):
        for y in (-1.83,1.83):
            cube("Oak corner post",(x,y,1.72),(.18,.18,2.68),M["wood"],.035)
    for z in (.54,2.93):
        cube("Front timber beam",(0,-1.94,z),(4.85,.16,.16),M["wood"],.035)
    # Gable geometry across front/back
    for y in (-1.88,1.88):
        mesh("Plaster gable", [(-2.5,y,3.0),(2.5,y,3.0),(0,y,4.75)],[(0,1,2)],M["plaster"])
        rod("Gable brace",(-2.25,y-.02,3.05),(0,y-.02,4.55),.09,M["wood"])
        rod("Gable brace",(2.25,y-.02,3.05),(0,y-.02,4.55),.09,M["wood"])
    # Two roof planes as solid bevelled panels
    left=mesh("Roof left", [(-2.95,-2.25,2.95),(0,-2.25,4.85),(0,2.25,4.85),(-2.95,2.25,2.95)],
              [(0,1,2,3)],M["roof"])
    right=mesh("Roof right", [(0,-2.25,4.85),(2.95,-2.25,2.95),(2.95,2.25,2.95),(0,2.25,4.85)],
               [(0,1,2,3)],M["roof"])
    # Roof ridge and repeated raised tile strips create a handcrafted silhouette.
    rod("Roof ridge",(0,-2.35,4.88),(0,2.35,4.88),.12,M["rooflight"])
    for side in (-1,1):
        for i in range(7):
            y=-1.85+i*.60
            a=(side*.18,y,4.72); b=(side*2.7,y,3.10)
            rod("Raised roof seam",a,b,.035,M["rooflight"])
        cube("Eave fascia",(side*1.50,0,2.96),(.14,4.65,.18),M["wood"],.035)
    # Windows with recessed blue glass and frames
    for x in (-1.50,1.50):
        cube("Window recess",(x,-1.965,2.05),(.92,.08,.92),M["wood"],.05)
        cube("Window glass",(x,-2.02,2.05),(.72,.035,.72),M["window"],.025)
        cube("Window vertical muntin",(x,-2.05,2.05),(.055,.025,.74),M["cream"],.01)
        cube("Window horizontal muntin",(x,-2.05,2.05),(.74,.025,.055),M["cream"],.01)
        cube("Window sill",(x,-2.08,1.56),(1.05,.20,.13),M["wood2"],.035)
        cube("Window flower box",(x,-2.16,1.45),(.82,.18,.16),M["wood"],.03)
        for j in range(3):
            uv("Flower", (x-.24+j*.24,-2.22,1.57),(.08,.07,.08),M["flower"],ico=True)
    # Door, arch trim, handle, step and lanterns
    cube("Front door",(0,-1.97,1.38),(1.0,.14,2.0),M["wood"],.07)
    cube("Door inset",(0,-2.06,1.43),(.72,.035,1.52),M["wood2"],.035)
    cube("Door upper window",(0,-2.09,1.88),(.42,.025,.42),M["window"],.025)
    uv("Door knob",(.34,-2.12,1.28),(.055,.035,.055),M["gold"])
    cube("Front doorstep",(0,-2.20,.31),(1.6,.65,.22),M["stone2"],.07)
    for x in (-.82,.82):
        cube("Lantern mount",(x,-2.02,2.58),(.12,.16,.18),M["wood"],.025)
        uv("Warm lantern",(x,-2.13,2.39),(.12,.12,.18),M["gold"])
        uv("Lantern core",(x,-2.24,2.39),(.055,.055,.095),M["flower"])
    # Chimney with cap
    cube("Chimney",(1.68,.78,4.05),(.55,.55,1.55),M["stone"],.07)
    cube("Chimney crown",(1.68,.78,4.84),(.72,.70,.16),M["stone2"],.045)
    # A little welcome sign
    rod("Sign post",(2.85,-1.65,.35),(2.85,-1.65,1.40),.055,M["wood"])
    cube("Welcome sign",(2.85,-1.68,1.27),(.72,.12,.38),M["wood2"],.06)
    export_glb("next-world-cottage.glb")

def tree():
    clear()
    cylinder("Tree roots",(0,0,.14),.66,.25,M["wood"],12)
    # Tapered trunk sections and branching limbs
    cone("Main trunk",(0,0,1.25),.34,.19,2.35,M["wood"],12)
    branches=[((-0.05,0,1.5),(-.78,0,2.45)),((.05,.02,1.75),(.75,.02,2.65)),
              ((0,.04,2.0),(-.35,.04,3.05)),((.03,-.02,2.15),(.35,-.02,3.25))]
    for a,b in branches: rod("Branch",a,b,.12,M["wood"],10)
    # Layered low-poly canopy clusters, with small sunlit leaf puffs.
    clusters=[(-.78,0,2.63,.88),(.72,.02,2.82,.91),(-.33,.03,3.30,.98),(.35,-.03,3.48,.93),(0,.12,2.95,1.12)]
    for i,(x,y,z,r) in enumerate(clusters):
        uv("Canopy | faceted mass",(x,y,z),(r,r*.82,r*.86),M["leaf"] if i%2==0 else M["leaf2"],ico=True)
    for i in range(18):
        ang=random.random()*math.tau; rr=random.uniform(.35,1.05)
        x=math.cos(ang)*rr; y=math.sin(ang)*rr*.7; z=random.uniform(2.5,3.85)
        if x*x+y*y<1.2:
            uv("Leaf cluster highlight",(x,y,z),(.13,.13,.14),M["leaf2"],ico=True)
    # Hanging lantern and scattered blossoms
    curve_line("Lantern hook",[(.30,-.24,2.55),(.48,-.24,2.38),(.62,-.24,2.38)],.025,M["gold"])
    uv("Tree lantern",(.64,-.24,2.19),(.12,.12,.16),M["gold"])
    uv("Tree lantern glow",(.64,-.34,2.19),(.055,.025,.09),M["flower"])
    for i in range(7):
        a=i*math.tau/7
        uv("Canopy blossom",(math.cos(a)*.58,-.52,3.0+math.sin(a)*.38),(.07,.05,.07),M["flower"],ico=True)
    # Small stones and mushrooms at the foot
    for i in range(4):
        a=i*math.tau/4
        uv("Root stone",(math.cos(a)*.54,math.sin(a)*.50,.10),(.20,.15,.11),M["stone2"],ico=True)
    for x in (-.48,.48):
        cylinder("Mushroom stem",(x,-.55,.18),.045,.22,M["cream"],10)
        uv("Mushroom cap",(x,-.55,.30),(.16,.14,.08),M["rooflight"],ico=True)
    export_glb("next-world-tree.glb")

def portal():
    clear()
    # Monumental doorway built from individually modeled stone blocks.
    for x in (-1.35,1.35):
        cube("Portal footing",(x,0,.22),(.95,1.0,.44),M["stone2"],.10)
        cube("Portal pillar",(x,0,1.65),(.68,.72,2.65),M["stone"],.12)
        for z in (.72,1.18,1.65,2.12,2.58):
            cube("Pillar carved band",(x,-.385,z),(.76,.06,.075),M["stone2"],.025)
        for y in (-.40,.40):
            uv("Pillar rune",(x,y,2.72),(.09,.06,.09),M["mint"],ico=True)
    # Curved crown ring: a true curve gives smooth highlights in game lighting.
    pts=[]
    for i in range(25):
        a=math.pi*i/24
        pts.append((1.35*math.cos(a),0,2.65+1.35*math.sin(a)))
    curve_line("Portal crown | brass inlay",pts,.17,M["gold"])
    inner=[]
    for i in range(25):
        a=math.pi*i/24
        inner.append((1.12*math.cos(a),-.02,2.65+1.12*math.sin(a)))
    curve_line("Portal energy rim",inner,.065,M["mint"])
    # Glowing destination surface, with concentric ripples.
    cube("Portal surface",(0,.12,1.78),(2.20,.10,2.12),M["blue"],.16)
    for z in (.85,1.35,1.85,2.35):
        curve_line("Portal ripple",[(-.88,-.02,z),(-.50,-.03,z+.08),(0,-.04,z+.12),(.50,-.03,z+.08),(.88,-.02,z)],.018,M["mint"])
    cube("Portal threshold",(0,-.10,.18),(3.25,1.05,.30),M["stone2"],.10)
    for x in (-.95,-.48,0,.48,.95):
        uv("Threshold light",(x,-.67,.22),(.07,.035,.035),M["mint"])
    # Floating runic shards
    for s in (-1,1):
        o=cone("Floating rune shard",(s*1.95,-.10,1.75),.18,0,.55,M["mint"],6)
        o.rotation_euler[1]=s*.35
    export_glb("next-world-portal.glb")

def floating_island():
    clear()
    # Organic tapered island mesh with layered, uneven rocky underside.
    n=16; rings=4; verts=[]; faces=[]
    radii=[2.55,2.35,1.62,.62]
    zs=[0,-.55,-1.45,-2.18]
    for j in range(rings):
        for i in range(n):
            a=math.tau*i/n
            wobble=1+0.10*math.sin(a*3+0.4)+0.06*math.cos(a*5)
            r=radii[j]*wobble
            verts.append((math.cos(a)*r,math.sin(a)*r*.82,zs[j]+(0.10*math.sin(a*4) if j==0 else 0)))
    for j in range(rings-1):
        for i in range(n):
            a=j*n+i; b=j*n+(i+1)%n; c=(j+1)*n+(i+1)%n; d=(j+1)*n+i
            faces.append((a,b,c,d))
    faces.append(tuple((rings-1)*n+i for i in range(n)))
    mesh("Floating island | faceted basalt",verts,faces,M["rock"])
    # Top turf is a separate sculpted cap.
    topverts=[(0,0,.07)]
    for i in range(n):
        a=math.tau*i/n; r=2.58*(1+.07*math.sin(a*3))
        topverts.append((math.cos(a)*r,math.sin(a)*r*.82,.04+.06*math.sin(a*4)))
    topfaces=[]
    for i in range(n): topfaces.append((0,i+1,(i+1)%n+1))
    mesh("Island meadow",topverts,topfaces,M["grass"])
    # Rock facets, hanging crystal clusters and grassy edges.
    for i in range(11):
        a=i*math.tau/11; r=random.uniform(1.7,2.25)
        uv("Rock outcrop",(math.cos(a)*r,math.sin(a)*r*.8,-.52-random.random()*.55),
           (.28,.25,.38),M["rock2"],ico=True)
    for i in range(5):
        a=i*math.tau/5
        x=math.cos(a)*1.0; y=math.sin(a)*.78
        o=cone("Hanging crystal",(x,y,-1.68),.22,0,.72,M["blue"],6)
        o.rotation_euler[1]=math.cos(a)*.22
    # Grass hummocks and flowers on the plateau
    for i in range(12):
        a=random.random()*math.tau; r=random.uniform(.6,2.0)
        x=math.cos(a)*r; y=math.sin(a)*r*.72
        uv("Grass tuft",(x,y,.17),(.18,.15,.10),M["grass2"],ico=True)
    # Tiny central landmark tree makes the island a ready-to-use diorama.
    cylinder("Island sapling trunk",(0,.30,.62),.09,.95,M["wood"],10)
    for z,r in ((.92,.48),(1.28,.38),(1.58,.26)):
        uv("Island sapling crown",(0,.30,z),(r,r,r),M["leaf"],ico=True)
    for x in (-.85,.78):
        cylinder("Mushroom stem",(x,-.55,.25),.05,.22,M["cream"],10)
        uv("Mushroom cap",(x,-.55,.38),(.16,.15,.08),M["rooflight"],ico=True)
    export_glb("next-world-floating-island.glb")

def airship():
    clear()
    # Cute explorer airship, with timber gondola and balloon envelope.
    uv("Balloon envelope",(0,0,2.45),(1.35,.86,1.18),M["canvas"])
    # Balloon gores and crown bands
    for i in range(10):
        a=i*math.tau/10
        x=math.cos(a)*1.17; y=math.sin(a)*.76
        curve_line("Balloon stitched seam",[(0,0,3.58),(x*.55,y*.55,3.20),(x,y,2.45),(x*.62,y*.62,1.78),(0,0,1.28)],.018,M["rooflight"])
    uv("Balloon crown",(0,0,3.59),(.20,.20,.12),M["gold"])
    # Four suspension ropes
    for x in (-.72,.72):
        for y in (-.42,.42):
            rod("Suspension rope",(x,y,1.68),(x*.60,y*.60,.78),.025,M["wood"])
    # Gondola
    uv("Airship gondola",(0,0,.70),(1.12,.60,.34),M["wood"])
    cube("Gondola deck",(0,0,.87),(1.72,.86,.16),M["wood2"],.12)
    for x in (-.78,.78):
        for y in (-.34,.34):
            cube("Deck railing post",(x,y,1.10),(.09,.09,.50),M["gold"],.025)
    for y in (-.34,.34):
        cube("Deck railing",(0,y,1.30),(1.62,.08,.08),M["gold"],.03)
    # Cabin, portholes, tail fin and steering wheel
    cube("Pilot cabin",(0,-.03,1.14),(.76,.54,.50),M["jacket"],.10)
    cube("Cabin window",(0,-.32,1.20),(.42,.035,.22),M["window"],.04)
    cube("Cabin roof",(0,-.03,1.43),(.94,.70,.12),M["roof"],.06)
    for x in (-.48,.48):
        cylinder("Cabin porthole",(x,-.322,1.15),.085,.035,M["gold"],16,rot=(math.pi/2,0,0))
    rod("Steering column",(.38,-.20,1.0),(.38,-.20,1.45),.035,M["wood"])
    bpy.ops.mesh.primitive_torus_add(major_radius=.23,minor_radius=.025,major_segments=16,minor_segments=8,location=(.38,-.20,1.48),rotation=(math.pi/2,0,0))
    finish(bpy.context.object,M["gold"],0,True)
    # Rear stabilizer and two small propeller-like decorative fins (nonfunctional fantasy styling).
    cube("Tail boom",(0,.82,.72),(.18,1.2,.16),M["wood"],.04)
    cube("Tail fin",(0,1.32,.95),(.12,.52,.52),M["rooflight"],.05)
    for s in (-1,1):
        cube("Side fin",(s*.92,.40,.66),(.45,.12,.12),M["gold"],.04)
    export_glb("next-world-airship.glb")

def main():
    hero()
    cottage()
    tree()
    portal()
    floating_island()
    airship()
    print("NEXT WORLD pack ready:",OUT)

if __name__=="__main__":
    main()
