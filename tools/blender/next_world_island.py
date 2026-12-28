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
    # A triangulated, asymmetrical island crown with natural radial variation.
    N=96; rings=18; verts=[];faces=[]
    for j in range(rings+1):
        t=j/rings
        for i in range(N):
            a=math.tau*i/N
            edge=1+.075*math.sin(5*a+0.4)+.045*math.sin(9*a-1.1)+.025*math.cos(13*a)
            r=12.4*t*edge
            x=r*math.cos(a);y=r*math.sin(a)
            z=4.2 + .75*math.sin(2*a+1)*t**1.5 + .42*math.cos(5*a)*t**2 + .35*math.sin(3*a+1)*t**3
            if t>.78:z-=.25*((t-.78)/.22)**1.5
            verts.append((x,y,z))
    for j in range(rings):
        for i in range(N):
            a=j*N+i;b=j*N+(i+1)%N;c=(j+1)*N+(i+1)%N;d=(j+1)*N+i
            faces.append((a,b,c,d))
    faces.append(tuple(range(N-1,-1,-1)))
    mesh=bpy.data.meshes.new("Organic triangulated meadow");mesh.from_pydata(verts,[],faces);mesh.materials.append(M["grass"]);mesh.materials.append(M["grass2"])
    obj=bpy.data.objects.new("Island crown | sculpted meadow",mesh);bpy.context.collection.objects.link(obj)
    for p in mesh.polygons:p.material_index=1 if random.random()<.17 else 0
    sub=obj.modifiers.new("Terrain smoothing","SUBSURF");sub.levels=1
    sol=obj.modifiers.new("Earth mantle","SOLIDIFY");sol.thickness=.65
    # Tapered, broken rock mass below the crown, with faceted strata.
    profile=[(0,4.0),(7.5,3.8),(10.7,2.8),(10.0,1.4),(7.8,-1.0),(5.6,-3.3),(3.1,-5.2),(0,-6.2)]
    vv=[];ff=[];N2=72
    for k,(rad,z) in enumerate(profile):
        for i in range(N2):
            a=math.tau*i/N2;noise=1+.045*math.sin(7*a+k)+.025*math.cos(11*a-k*.7)
            rr=rad*noise
            vv.append((rr*math.cos(a),rr*math.sin(a),z+.14*math.sin(4*a+k)))
    for k in range(len(profile)-1):
        for i in range(N2):
            a=k*N2+i;b=k*N2+(i+1)%N2;c=(k+1)*N2+(i+1)%N2;d=(k+1)*N2+i;ff.append((a,b,c,d))
    ff.append(tuple(range((len(profile)-1)*N2,len(profile)*N2)))
    me=bpy.data.meshes.new("Layered floating rock mesh");me.from_pydata(vv,[],ff);me.materials.append(M["rock"]);me.materials.append(M["rock2"]);me.materials.append(M["rock3"])
    ob=bpy.data.objects.new("Floating island | exposed geological cliffs",me);bpy.context.collection.objects.link(ob)
    for p in me.polygons:p.material_index=random.choices([0,1,2],[.62,.29,.09])[0]
    bevel=ob.modifiers.new("Weathered rock edges","BEVEL");bevel.width=.12;bevel.segments=2
    # Strata bands follow the cliff contours in broken segments.
    for z,rad in [(2.8,10.1),(1.2,9.1),(-.8,7.4),(-2.7,5.5)]:
        for i in range(24):
            a=math.tau*i/24
            rr=rad*(1+.04*math.sin(5*a))
            o=uv("Cliff | mineral outcrop",(rr*math.cos(a),rr*math.sin(a),z+.13*math.sin(3*a)),(.65,.34,.20),M["rock3"] if i%4==0 else M["rock2"],1)
            o.rotation_euler[2]=a
    # Hanging stone teeth beneath the island.
    for i in range(17):
        a=math.tau*i/17;r=random.uniform(3.2,8.0);z=random.uniform(-4.4,-2.3);h=random.uniform(1.0,3.2)
        o=cone("Island underside | broken hanging shard",(r*math.cos(a),r*math.sin(a),z-h/2),random.uniform(.45,.9),.04,h,M["rock"],7);o.rotation_euler[1]=random.uniform(-.3,.3)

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
    # A bare, weather-beaten floating island: no buildings, trees, shrines or props.
    M["grass"].diffuse_color=(.105,.145,.105,1)
    p=M["grass"].node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(.105,.145,.105,1)
    p.inputs["Roughness"].default_value=.94
    M["rock"].diffuse_color=(.105,.125,.14,1)
    M["rock"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.105,.125,.14,1)
    M["rock2"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.22,.22,.205,1)
    M["rock3"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.31,.30,.27,1)
    terrain()
    # Add subtle geological roughness to the crown so it reads less like a toy.
    crown=bpy.data.objects.get("Island crown | sculpted meadow")
    if crown:
        tex=bpy.data.textures.new("Rain-carved terrain noise",type="CLOUDS")
        tex.noise_scale=1.35;tex.noise_depth=2
        dis=crown.modifiers.new("Eroded natural surface","DISPLACE")
        dis.texture=tex;dis.strength=.22;dis.mid_level=.52
        sub=crown.modifiers.get("Terrain smoothing")
        if sub:sub.levels=2
    # Sparse gravel and fractured stone on the otherwise empty plateau.
    for i in range(95):
        a=random.random()*math.tau;r=random.uniform(2.0,11.4)
        x=r*math.cos(a);y=r*math.sin(a)
        o=uv("Bare island | scattered wet scree",(x,y,4.35+random.uniform(-.02,.08)),
             (random.uniform(.08,.34),random.uniform(.08,.27),random.uniform(.035,.12)),
             random.choice([M["rock"],M["rock2"],M["rock3"]]),1)
        o.rotation_euler[2]=random.random()*math.tau
    # A cold, overcast sky and soft diffuse light.
    world=bpy.context.scene.world;world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.095,.13,.18,1)
    bg.inputs["Strength"].default_value=.42
    bpy.ops.object.light_add(type="AREA",location=(-10,-8,24));light=bpy.context.object
    light.name="Storm sky | broad diffuse light";light.data.energy=3100
    light.data.shape="DISK";light.data.size=22
    light.rotation_euler=(math.radians(18),0,math.radians(-18))
    # Rain streaks in the camera view, with varied lengths and slight wind slant.
    rain=material("Weather | rain streaks",(.34,.42,.48),.25,.05)
    for i in range(420):
        x=random.uniform(-18,18);y=random.uniform(-18,18);z=random.uniform(7,23)
        length=random.uniform(.28,.85)
        rod("Weather | falling rain", (x,y,z),(x-.12,y+.04,z-length),random.uniform(.008,.015),rain)
    # A few low storm-cloud banks frame the island without hiding its silhouette.
    for cx,cy,cz,scale in [(-18,-5,1,1.15),(17,-1,2,1.0),(-12,15,0,1.0),(12,16,-1,1.15),(0,-20,-1,1.1)]:
        for i in range(7):
            a=i*math.tau/7
            uv("Storm clouds | low mist bank",
               (cx+math.cos(a)*1.8*scale,cy+math.sin(a)*1.2*scale,cz+random.uniform(-.2,.2)),
               (1.9*scale,1.5*scale,.72*scale),M["cloud"],2)
    bpy.ops.object.camera_add(location=(28,-36,23));cam=bpy.context.object
    direction=Vector((0,0,-.2))-cam.location
    cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler();cam.data.lens=48
    scene=bpy.context.scene;scene.camera=cam;scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.view_settings.view_transform="AgX"
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=os.path.join(ROOT,"assets","next-world","previews","floating-island.png")
    blend=os.path.join(OUT,"next-world-floating-island.blend")
    glb=os.path.join(OUT,"next-world-floating-island.glb")
    os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(filepath=glb,export_format="GLB",use_selection=True,export_apply=True,export_materials="EXPORT")
    print("RAINY EMPTY ISLAND READY",blend,glb,scene.render.filepath)
if __name__=="__main__":build()
