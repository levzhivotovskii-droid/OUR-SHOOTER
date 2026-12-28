# NEXT WORLD — Floating Homeland Island
# Deterministic Blender scene generator. Exports editable .blend and game-ready .glb.
import bpy, math, os, random
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"assets","next-world","models")
os.makedirs(OUT,exist_ok=True)
random.seed(20261229)

def material(name,color,rough=.7,metal=0,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    if emission:
        e=p.inputs.get("Emission Color") or p.inputs.get("Emission")
        if e:e.default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=emission
    return m
M={
"grass":material("Island | velvet alpine grass",(0.16,.31,.16)),
"grass2":material("Island | sunlit meadow",(0.34,.48,.21)),
"soil":material("Island | deep umber earth",(.22,.13,.09)),
"rock":material("Island | weathered slate",(.20,.24,.25)),
"rock2":material("Island | warm granite",(.38,.34,.27)),
"rock3":material("Island | pale mineral seams",(.53,.48,.36)),
"water":material("Waterfalls | glacial turquoise",(.035,.39,.49),.18,.18,.45),
"waterdeep":material("Pond | deep blue",(.015,.16,.23),.12,.1,.25),
"wood":material("Buildings | aged cedar",(.25,.12,.065)),
"woodlight":material("Buildings | honey timber",(.52,.30,.13)),
"stone":material("Buildings | ivory limestone",(.69,.61,.45)),
"roof":material("Buildings | midnight blue slate",(.055,.13,.19),.38),
"gold":material("Magic | antique gold",(.78,.51,.17),.25,.78,.15),
"crystal":material("Magic | luminous aquamarine",(.12,.75,.82),.16,.25,2.1),
"violet":material("Magic | amethyst",(.39,.18,.72),.16,.2,1.3),
"leaves":material("Trees | deep pine",(.045,.19,.12)),
"leaves2":material("Trees | bright foliage",(.22,.39,.16)),
"flower":material("Flowers | alpine saffron",(.95,.53,.13),.35,0,.2),
"flower2":material("Flowers | alpine violet",(.54,.30,.78),.35,0,.2),
"cloud":material("Clouds | pearly mist",(.78,.88,.90),.9),
"glass":material("Windows | warm amber",(.95,.48,.13),.2,.1,1.0)
}
def finish(o,ma=None,bevel=.04):
    if ma:o.data.materials.append(ma)
    if bevel and o.type=="MESH":
        b=o.modifiers.new("Soft crafted edges","BEVEL");b.width=bevel;b.segments=2
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def cube(n,loc,scale,ma,bev=.04,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=n;o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return finish(o,ma,bev)
def uv(n,loc,scale,ma,sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc);o=bpy.context.object;o.name=n;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return finish(o,ma,0)
def cyl(n,loc,r,depth,ma,verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc);return finish(bpy.context.object,ma,.025)
def cone(n,loc,r1,r2,depth,ma,verts=12):
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=depth,location=loc);return finish(bpy.context.object,ma,.025)
def rod(n,a,b,r,ma):
    a=Vector(a);b=Vector(b);d=b-a;o=cyl(n,(a+b)*.5,r,d.length,ma,12);o.rotation_mode="QUATERNION";o.rotation_quaternion=d.to_track_quat("Z","Y");return o
def torus(n,loc,major,minor,ma):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=48,minor_segments=8,location=loc);return finish(bpy.context.object,ma,0)

def terrain():
    # New island silhouette based on the approved concept render:
    # broad, gently uneven meadow cap; tall fractured cliffs; a single tapered underside.
    N=128; rings=24; verts=[]; faces=[]
    for j in range(rings+1):
        t=j/rings
        for i in range(N):
            ang=math.tau*i/N
            edge=1+.035*math.sin(5*ang+.4)+.022*math.sin(9*ang-1.1)+.012*math.cos(13*ang)
            r=10.0*t*edge
            x=r*math.cos(ang); y=r*math.sin(ang)
            # Mostly level grassy plateau, with only soft natural undulation.
            z=4.25 + .16*math.sin(2*ang+1)*t**1.5 + .10*math.cos(5*ang)*t**2
            verts.append((x,y,z))
    for j in range(rings):
        for i in range(N):
            a=j*N+i; b=j*N+(i+1)%N
            c=(j+1)*N+(i+1)%N; d=(j+1)*N+i
            faces.append((a,b,c,d))
    faces.append(tuple(range(N-1,-1,-1)))
    mesh=bpy.data.meshes.new("Broad gently rolling meadow crown")
    mesh.from_pydata(verts,[],faces); mesh.materials.append(M["grass"]); mesh.materials.append(M["grass2"])
    crown=bpy.data.objects.new("NEW ISLAND | broad grassy crown",mesh); bpy.context.collection.objects.link(crown)
    for p in mesh.polygons: p.material_index=0
    sub=crown.modifiers.new("Soft terrain smoothing","SUBSURF"); sub.levels=1
    sol=crown.modifiers.new("Natural soil lip","SOLIDIFY"); sol.thickness=.8
    # Smart UVs let the detailed grass/stone textures read across the exported GLB.
    bpy.ops.object.select_all(action="DESELECT"); crown.select_set(True); bpy.context.view_layer.objects.active=crown
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(island_margin=.015); bpy.ops.object.mode_set(mode="OBJECT")

    # A continuous rocky mass: near-vertical upper cliff wall, then a long pointed keel.
    profile=[(0,3.95),(7.2,3.85),(9.5,3.15),(9.8,1.9),(8.9,.45),(7.2,-1.45),(5.2,-3.35),(3.1,-5.15),(1.15,-6.65),(0,-7.15)]
    vv=[]; ff=[]; N2=128
    for k,(rad,z) in enumerate(profile):
        for i in range(N2):
            ang=math.tau*i/N2
            noise=1+.028*math.sin(7*ang+k*.7)+.018*math.cos(11*ang-k*.45)
            rr=rad*noise
            zz=z+.10*math.sin(4*ang+k*.6)
            vv.append((rr*math.cos(ang),rr*math.sin(ang),zz))
    for k in range(len(profile)-1):
        for i in range(N2):
            a=k*N2+i; b=k*N2+(i+1)%N2
            c=(k+1)*N2+(i+1)%N2; d=(k+1)*N2+i
            ff.append((a,b,c,d))
    ff.append(tuple(range((len(profile)-1)*N2,len(profile)*N2)))
    me=bpy.data.meshes.new("Layered cliff and pointed stone keel")
    me.from_pydata(vv,[],ff)
    for key in ("rock","rock2","rock3"): me.materials.append(M[key])
    cliffs=bpy.data.objects.new("NEW ISLAND | sheer layered stone cliffs and pointed base",me)
    bpy.context.collection.objects.link(cliffs)
    for poly in me.polygons:
        # Pale mineral bands are sparse and naturally stratified.
        h=poly.center.z if poly.center else 0
        poly.material_index=2 if (-1.5<h<2.8 and random.random()<.12) else (1 if random.random()<.34 else 0)
    bevel=cliffs.modifiers.new("Weathered broken cliff edges","BEVEL")
    bevel.width=.075; bevel.segments=2
    bpy.ops.object.select_all(action="DESELECT"); cliffs.select_set(True); bpy.context.view_layer.objects.active=cliffs
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(island_margin=.012); bpy.ops.object.mode_set(mode="OBJECT")

    # A few broken ledges make the cliff face read as real layered geology, not a smooth cone.
    for z,rad in [(2.55,9.25),(1.15,8.85),(-.55,7.65),(-2.25,5.95),(-3.85,4.35)]:
        for i in range(32):
            ang=math.tau*i/32
            rr=rad*(1+.025*math.sin(5*ang))
            size=random.uniform(.38,.72)
            o=uv("NEW ISLAND | fractured rock ledge",
                 (rr*math.cos(ang),rr*math.sin(ang),z+.12*math.sin(3*ang)),
                 (size,random.uniform(.22,.38),random.uniform(.16,.27)),
                 M["rock3"] if i%7==0 else M["rock2"],1)
            o.rotation_euler[2]=ang
    # Small irregular stone teeth beneath the taper, without floating decorative chunks.
    for i in range(10):
        ang=math.tau*i/10
        r=random.uniform(2.2,4.2); z=random.uniform(-4.9,-3.7); h=random.uniform(1.0,2.1)
        o=cone("NEW ISLAND | underside rock tooth",
               (r*math.cos(ang),r*math.sin(ang),z-h/2),
               random.uniform(.35,.62),.025,h,M["rock"],7)
        o.rotation_euler[1]=random.uniform(-.18,.18)

def pine(x,y,s=1):
    base=4.4
    cyl("Ancient pine | trunk",(x,y,base+.65*s),.16*s,1.3*s,M["wood"],12)
    for z,r in [(base+.95,.85),(base+1.55,.68),(base+2.05,.48)]:
        cone("Ancient pine | layered boughs",(x,y,z*s+(1-s)*base),r*s,.04,1.35*s,M["leaves"] if z==base+1.55 else M["leaves2"],9)
def rock_cluster(x,y,s=1):
    for i in range(random.randint(3,6)):
        a=random.random()*math.tau;r=random.uniform(.1,.8)*s
        o=uv("Meadow | natural boulder",(x+math.cos(a)*r,y+math.sin(a)*r,4.4+random.uniform(.1,.5)*s),(random.uniform(.25,.65)*s,random.uniform(.25,.55)*s,random.uniform(.2,.48)*s),random.choice([M["rock"],M["rock2"]]),1)
        o.rotation_euler[2]=random.random()*math.tau
def flower_patch(x,y):
    for i in range(13):
        a=random.random()*math.tau;r=random.random()*.85
        xx=x+math.cos(a)*r;yy=y+math.sin(a)*r
        rod("Meadow | flower stem",(xx,yy,4.35),(xx,yy,4.60),.018,M["leaves"])
        uv("Meadow | wildflower",(xx,yy,4.63),(.10,.10,.08),random.choice([M["flower"],M["flower2"]]),1)

def cabin():
    # The player's first homestead: timber, stone footings, roof, porch and windows.
    x=-3.6;y=-1.5;z=4.55
    cube("Homestead | stone foundation",(x,y,z+.25),(4.5,3.8,.55),M["stone"],.12)
    cube("Homestead | timber cottage",(x,y,z+1.55),(3.9,3.25,2.65),M["wood"],.07)
    cube("Homestead | front plaster panel",(x,y-1.66,z+1.55),(3.2,.08,2.2),M["stone"],.025)
    # Pitched roof as two sloping slabs.
    cube("Homestead | roof left slope",(x-1.0,y,z+3.1),(2.35,3.75,.22),M["roof"],.04,rot=(0,-.55,0))
    cube("Homestead | roof right slope",(x+1.0,y,z+3.1),(2.35,3.75,.22),M["roof"],.04,rot=(0,.55,0))
    cube("Homestead | front door",(x,y-1.73,z+1.0),(.82,.10,1.8),M["woodlight"],.035)
    uv("Homestead | brass door knob",(x+.28,y-1.81,z+1.0),(.06,.04,.06),M["gold"],2)
    for wx in (x-1.25,x+1.25):
        cube("Homestead | amber window",(wx,y-1.73,z+1.8),(.55,.09,.65),M["glass"],.025)
        cube("Homestead | window crossbar",(wx,y-1.80,z+1.8),(.06,.04,.68),M["woodlight"],.01)
    cube("Homestead | porch deck",(x,y-2.25,z+.38),(4.2,1.1,.18),M["woodlight"],.04)
    for dx in (-1.75,1.75):
        cube("Homestead | porch post",(x+dx,y-2.55,z+1.0),(.13,.13,1.3),M["woodlight"],.025)
    cube("Homestead | porch lintel",(x,y-2.55,z+1.65),(3.7,.15,.15),M["woodlight"],.03)

def magic_grove():
    # A landmark shrine and three collectible-looking magical crystals.
    x=4.7;y=2.2;z=4.5
    cyl("Ancient shrine | stepped plinth",(x,y,z+.18),2.0,.38,M["stone"],8)
    cyl("Ancient shrine | gold ring",(x,y,z+.42),1.72,.10,M["gold"],48)
    for i in range(8):
        a=i*math.tau/8
        xx=x+1.28*math.cos(a);yy=y+1.28*math.sin(a)
        cube("Ancient shrine | standing rune",(xx,yy,z+.92),(.18,.18,1.0),M["stone"],.035,rot=(0,0,a))
        uv("Ancient shrine | rune light",(xx,yy,z+1.48),(.10,.10,.10),M["crystal"],2)
    torus("Ancient shrine | floating magic halo",(x,y,z+2.15),.88,.055,M["gold"])
    uv("Ancient shrine | heart crystal",(x,y,z+1.85),(.45,.45,.82),M["crystal"],2)
    for i,ma in enumerate([M["crystal"],M["violet"],M["crystal"]]):
        a=i*math.tau/3+.4;xx=x+3.0*math.cos(a);yy=y+2.8*math.sin(a)
        cyl("Magic grove | crystal pedestal",(xx,yy,z+.25),.42,.5,M["stone"],8)
        o=uv("Magic grove | faceted crystal",(xx,yy,z+1.0),(.38,.38,.9),ma,1);o.rotation_euler[1]=.22
        torus("Magic grove | orbit ring",(xx,yy,z+1.0),.62,.025,M["gold"])

def waterfalls():
    # Several narrow water ribbons spill from the rim into the cloud sea.
    for x,y,h,w in [(-7.2,6.8,5.6,.72),(7.7,5.2,6.5,.58),(1.2,-9.4,5.4,.48)]:
        cube("Waterfall | translucent vertical ribbon",(x,y,1.0-h/2),(w,.12,h),M["water"],.02)
        for k in range(5):
            uv("Waterfall | spray bead",(x+random.uniform(-.4,.4),y-.1,random.uniform(-1.6,2.6)),(.12,.12,.25),M["water"],1)
    # Small stream crossing the meadow toward a natural spring pool.
    for i in range(15):
        x=-9+i*1.1;y=5.0+1.2*math.sin(i*.32)
        uv("Meadow | winding stream",(x,y,4.47),(.95,.36,.055),M["water"],2)
    uv("Spring pool | clear water",(7.4,-4.8,4.47),(2.1,1.45,.12),M["waterdeep"],2)
    torus("Spring pool | pebble rim",(7.4,-4.8,4.48),1.45,.13,M["rock2"])

def floating_islets():
    for x,y,z,s in [(-15,3,-2,1.4),(14,7,-1,1.15),(10,-12,-3,1.0),(-11,-10,-2.5,.85)]:
        uv("Satellite islet | rock body",(x,y,z),(2.2*s,1.8*s,1.1*s),M["rock"],2)
        uv("Satellite islet | moss cap",(x,y,z+.68*s),(1.7*s,1.4*s,.28*s),M["grass2"],2)
        for i in range(3):
            a=i*math.tau/3;uv("Satellite islet | crystal",(x+math.cos(a)*.5*s,y+math.sin(a)*.5*s,z+1.1*s),(.18*s,.18*s,.52*s),M["crystal"],1)

def clouds():
    for cx,cy,cz,s in [(-18,-5,-1,1.2),(17,-1,1,1.1),(-12,15,-.5,1.0),(12,16,-2,1.3),(0,-20,-2,1.2)]:
        for i in range(7):
            a=i*math.tau/7
            uv("Cloud ocean | soft cloud bank",(cx+math.cos(a)*1.8*s,cy+math.sin(a)*1.2*s,cz+random.uniform(-.25,.25)),(1.8*s,1.4*s,.85*s),M["cloud"],2)

def build():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    # Empty floating island: only the meadow crown and geological underside.
    M["grass"].diffuse_color=(.42,.62,.29,1)
    p=M["grass"].node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(.30,.48,.19,1)
    p.inputs["Roughness"].default_value=.92
    M["grass2"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.48,.66,.28,1)
    M["rock"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.24,.29,.32,1)
    M["rock2"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.53,.48,.39,1)
    M["rock3"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.70,.65,.53,1)
    terrain()
    crown=bpy.data.objects.get("Island crown | sculpted meadow")
    if crown:
        tex=bpy.data.textures.new("Soft natural meadow noise",type="CLOUDS")
        tex.noise_scale=1.8;tex.noise_depth=2
        dis=crown.modifiers.new("Gentle meadow variation","DISPLACE")
        dis.texture=tex;dis.strength=.045;dis.mid_level=.52
    world=bpy.context.scene.world;world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.62,.80,.98,1);bg.inputs["Strength"].default_value=.72
    bpy.ops.object.light_add(type="AREA",location=(-10,-8,24));light=bpy.context.object
    light.name="Soft bright daylight";light.data.energy=4300;light.data.shape="DISK";light.data.size=24
    light.rotation_euler=(math.radians(18),0,math.radians(-18))
    bpy.ops.object.light_add(type="SUN",location=(0,0,18));sun=bpy.context.object
    sun.name="Warm clear-day sun";sun.data.energy=2.2
    sun.rotation_euler=(math.radians(24),math.radians(-18),math.radians(-28))
    bpy.ops.object.camera_add(location=(28,-36,23));cam=bpy.context.object
    direction=Vector((0,0,-.25))-cam.location
    cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler();cam.data.lens=55
    scene=bpy.context.scene;scene.camera=cam;scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.view_settings.view_transform="AgX";scene.render.image_settings.file_format="PNG"
    scene.render.filepath=os.path.join(ROOT,"assets","next-world","previews","floating-island.png")
    blend=os.path.join(OUT,"next-world-floating-island.blend");glb=os.path.join(OUT,"next-world-floating-island.glb")
    os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    bpy.ops.object.select_all(action="SELECT");bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(filepath=glb,export_format="GLB",use_selection=True,export_apply=True,export_materials="EXPORT")
    print("EMPTY BRIGHT 20M FLOATING ISLAND READY",blend,glb,scene.render.filepath)
if __name__=="__main__":build()
