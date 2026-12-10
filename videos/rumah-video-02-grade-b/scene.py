"""Vertical architectural construction time-lapse. Units are metres."""
from pathlib import Path
import bpy, sys, random, math, time, json
from mathutils import Vector
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
rng=random.Random(9327)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
items=[]
def add(name,data,start=1,end=301):
    obj=bpy.data.objects.new(name,data)
    sc.collection.objects.link(obj)
    if start!=1 or end!=301:items.append((obj,start,end))
    return obj

def base(name,col,rough=.56,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    for key,v in [('Base Color',(*col,1)),('Roughness',rough),('Metallic',metal)]:bs.inputs[key].default_value=v
    return m

def scan(name,asset,tile,paint=None,mix=0,bump=.65,wet=False):
    m=base(name,(.3,.3,.3));tree=m.node_tree;n=tree.nodes;link=tree.links.new
    bs=n.get('Principled BSDF')
    def photo(label,noncolor):
        path=str(ASSETS/asset/(label+'.jpg'));t=n.new('ShaderNodeTexImage')
        t.image=bpy.data.images.load(path,check_existing=True)
        if noncolor:t.image.colorspace_settings.name='Non-Color'
        return t.outputs['Color']
    m['tile']=tile
    color=photo('color',False)
    if paint:
        blend=n.new('ShaderNodeMixRGB');blend.inputs[0].default_value=mix;link(color,blend.inputs[1]);blend.inputs[2].default_value=(*paint,1);color=blend.outputs[0]
    link(color,bs.inputs['Base Color'])
    norm=n.new('ShaderNodeNormalMap');link(photo('normal',True),norm.inputs['Color']);norm.inputs['Strength'].default_value=bump
    if wet:
        # Local wet depressions share the road geometry, with scan detail breaking up each edge.
        uvw=n.new('ShaderNodeTexCoord')
        patch=n.new('ShaderNodeTexNoise');link(uvw.outputs['UV'],patch.inputs[0]);patch.inputs['Scale'].default_value=2.8;patch.inputs['Detail'].default_value=6.;patch.inputs['Distortion'].default_value=.33
        mask=n.new('ShaderNodeValToRGB');link(patch.outputs[0],mask.inputs[0])
        for e,pos,val in zip(mask.color_ramp.elements,[.50,.557],[0.,1.]):
            e.position=pos;e.color=(val,val,val,1)
        photo_rough=photo('rough',True)
        rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.32;rough.inputs['To Max'].default_value=.66;link(photo_rough,rough.inputs['Value'])
        pooled=n.new('ShaderNodeMixRGB');link(mask.outputs[0],pooled.inputs[0]);link(rough.outputs[0],pooled.inputs[1]);pooled.inputs[2].default_value=(.09,.09,.09,1);link(pooled.outputs[0],bs.inputs['Roughness'])
        tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.78;link(color,tint.inputs[1]);tint.inputs[2].default_value=(.48,.50,.48,1);link(tint.outputs[0],bs.inputs['Base Color'])
        strength=n.new('ShaderNodeMapRange');strength.inputs['To Min'].default_value=.81;strength.inputs['To Max'].default_value=.035;link(mask.outputs[0],strength.inputs['Value']);link(strength.outputs[0],norm.inputs['Strength'])
        bs.inputs['Coat Weight'].default_value=.10;bs.inputs['Coat Roughness'].default_value=.20
    elif (ASSETS/asset/'rough.jpg').exists():link(photo('rough',True),bs.inputs['Roughness'])
    link(norm.outputs[0],bs.inputs['Normal'])
    return m
def glow(name,col,strength):
    m=base(name,col);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=strength;return m

plaster=scan('Cat mineral gading','worn_cracked_plaster',3.9,(.82,.80,.72),.72,.35)
soffit=scan('Plafon krem','plastered_wall_04',3,(.70,.64,.54),.70,.25)
concrete=scan('Bekas cetak beton','concrete_wall_005',2.8)
stone=scan('Batu teras','concrete_pavement',2.3,(.27,.24,.19),.18)
dirty=scan('Kapur terkelupas','cracked_concrete_wall',3.1,(.26,.23,.17),.36)
oldpaint=scan('Plester kelabu hijau','cracked_concrete_wall',2.6,(.18,.26,.22),.56)
brick=scan('Pasangan bata','brick_wall_006',1.9)
dirt=scan('Tanah galian','brown_mud_leaves_01',2.15,(.135,.077,.042),.30)
road=scan('Aspal jalan', 'asphalt_02',4.30,bump=.80)
wood=scan('Jati diminyaki','weathered_planks',.90,(.32,.174,.072),.60,.34)
tile=scan('Genteng bakar','clay_roof_tiles_02',1.8,(.15,.067,.034),.6,.75)
gravel=scan('Kerikil','gravel_floor',.9)
iron=base('Besi hitam berpatina',(.072,.080,.074),.46,.53)
al=base('Aluminium champagne',(.34,.32,.28),.30,.72)
black=base('Gasket dan kabel',(.019,.016,.012),.62)
rust=base('Baja tulangan',(.145,.075,.040),.69,.40)
porcelain=base('Isolator',(.49,.46,.37),.28)
cushion=base('Linen zaitun',(.24,.24,.15),.89)
linen=base('Linen katun',(.66,.55,.39),.94)
warm=glow('Kaca lampu opal',(1,.65,.32),3)
glass=base('Kaca bening',(.93,.97,.96),.045)
# Thin panes transmit light through the furnished rooms and retain Fresnel reflections.
nt=glass.node_tree; bs=nt.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=1;bs.inputs['IOR'].default_value=1.47
trans=nt.nodes.new('ShaderNodeBsdfTransparent');trans.inputs[0].default_value=(.94,.98,.965,1)
spec=nt.nodes.new('ShaderNodeBsdfGlossy');spec.inputs['Roughness'].default_value=.028
fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.51
mixg=nt.nodes.new('ShaderNodeMixShader');nt.links.new(fr.outputs[0],mixg.inputs[0]);nt.links.new(trans.outputs[0],mixg.inputs[1]);nt.links.new(spec.outputs[0],mixg.inputs[2]);nt.links.new(mixg.outputs[0],nt.nodes.get('Material Output').inputs[0])

faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def mesh(name,verts,fs,mat,start=1,end=301,offset=(0,0,0)):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],fs);data.update();data.materials.append(mat)
    uv=data.uv_layers.new();scale=mat.get('tile',1)
    for p in data.polygons:
        axis=max(range(3),key=lambda i:abs(p.normal[i]))
        a,b=((1,2),(0,2),(0,1))[axis]
        for idx in p.loop_indices:
            v=verts[data.loops[idx].vertex_index];uv.data[idx].uv=((v[a]+offset[a])/scale,(v[b]+offset[b])/scale)
    return add(name,data,start,end)

def box(name,loc,size,mat,start=1,end=301,bevel=0):
    x,y,z=[s/2 for s in size];verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=mesh(name,verts,faces,mat,start,end,loc);o.location=loc
    if bevel:
        mod=o.modifiers.new('Arista','BEVEL');mod.width=bevel;mod.segments=2
        mod=o.modifiers.new('Normales','WEIGHTED_NORMAL')
    return o

def rod(name,a,b,r,mat,start=1,end=301):
    delta=Vector(b)-Vector(a);d=delta.length
    vs=[(r*cos(i*pi/5),r*sin(i*pi/5),z) for z in (-d/2,d/2) for i in range(10)]
    fs=[tuple(reversed(range(10))),tuple(range(10,20))]+[(i,(i+1)%10,(i+1)%10+10,i+10) for i in range(10)]
    o=mesh(name,vs,fs,mat,start,end);o.location=(Vector(a)+Vector(b))/2;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    return o

def wire(name,pts,r,mat,start=1,end=301):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=8;c.bevel_depth=r;c.bevel_resolution=1;c.materials.append(mat)
    s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for p,loc in zip(s.bezier_points,pts):p.co=loc;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    return add(name,c,start,end)

def area(name,loc,target,power,color,size,start=1):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size
    o=add(name,d,start);o.visible_glossy=False;o.visible_transmission=False;o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def lamp(name,loc,power,color,r,start=1):
    d=bpy.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=r;o=add(name,d,start);o.visible_glossy=False;o.visible_transmission=False;o.location=loc

def loadplant(name):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS/name/(name+'.gltf')))
    objs=[o for o in set(bpy.data.objects)-before if o.type=='MESH']
    if name in ('fern_02','shrub_02','shrub_04'):
        keep=[o for o in objs if o.name.endswith('_b')] or [sorted(objs,key=lambda a:a.name)[0]]
    else:keep=[o for o in objs if not o.name.endswith('_ground')]
    coll=bpy.data.collections.new('Scan '+name)
    corners=[o.matrix_world@Vector(v) for o in keep for v in o.bound_box]
    low=Vector(tuple(min(p[i] for p in corners) for i in range(3)));high=Vector(tuple(max(p[i] for p in corners) for i in range(3)))
    coll.instance_offset=((high.x+low.x)/2,(high.y+low.y)/2,low.z)
    for o in objs:
        for c in list(o.users_collection):c.objects.unlink(o)
        if o in keep:coll.objects.link(o)
    return coll,high.z-low.z
plants={name:loadplant(name) for name in ['potted_plant_02','potted_plant_04','fern_02','shrub_02','shrub_04','tree_small_02']}
def plant(name,loc,h,start):
    coll,original=plants[name];o=add(name+' spesimen',None,start);o.instance_type='COLLECTION';o.instance_collection=coll;o.location=loc
    scale=h/original;o.scale=(scale,scale,scale);o.rotation_euler.z=rng.uniform(-pi,pi)
def bowl(name,x,y,z,profile,mat,rx=1,ry=1,start=162):
    """Revolve an outside-to-inside profile with a visible rim and cavity."""
    n=48;vs=[];fs=[]
    for r,h in profile:
        for i in range(n):
            a=2*pi*i/n;vs.append((x+rx*r*cos(a),y+ry*r*sin(a),z+h))
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    ob=mesh(name,vs,fs,mat,start)
    for poly in ob.data.polygons:poly.use_smooth=True
    return ob

ceramic=base('Glasir putih susu',(.82,.80,.74),.24)
grout=base('Nat semen',(.27,.255,.22),.84)
cream=base('Keramik pasir',(.64,.56,.44),.39)
teal=base('Keramik hijau lumut',(.095,.202,.161),.32)
towel=base('Handuk katun',(.52,.43,.30),.93)
sheets=base('Katun seprai',(.76,.71,.60),.88)
throw=base('Tenun hijau',(.18,.26,.21),.88)
# Thread-scale variations on cotton, upholstery and linen.
for mat in [sheets,throw,towel,linen,cushion]:
    tree=mat.node_tree;nodes=tree.nodes;coord=nodes.new('ShaderNodeTexCoord')
    wave=nodes.new('ShaderNodeTexWave');wave.inputs['Scale'].default_value=165
    wave.inputs['Distortion'].default_value=.85;tree.links.new(coord.outputs['Object'],wave.inputs[0])
    bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.0007
    tree.links.new(wave.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])

def flooring(name,x0,x1,y0,y1,z,span,mat,st):
    nx=math.ceil((x1-x0)/span);ny=math.ceil((y1-y0)/span)
    for i in range(nx):
        for j in range(ny):
            w=(x1-x0)/nx;d=(y1-y0)/ny
            box(name,(x0+(i+.5)*w,y0+(j+.5)*d,z),(w-.004,d-.004,.018),mat,st,bevel=.0015)

# Heights are world metres. The finished tile surface is at 0.20.
F=.20
clay=[scan('Tanah bakar '+str(i),'plastered_wall_04',.7,c,.90,.19) for i,c in enumerate([(.43,.144,.069),(.51,.173,.078),(.408,.119,.051),(.48,.15,.072)])]
sage=scan('Lemari salam','plastered_wall_04',1.3,(.175,.268,.226),.97,.08)
oak=scan('Sungkai satin','weathered_planks',2.4,(.40,.235,.12),.71,.17)
sand=scan('Tegel kapur','concrete_pavement',2.5,(.56,.48,.37),.79,.20)
walnut=base('Kayu sawo',(.186,.086,.041),.42)
steel=base('Stainless sikat',(.50,.53,.53),.23,.84)
charcoal=base('Baja hitam satin',(.038,.043,.041),.32,.56)
amber=base('Amber',(.49,.206,.068),.35)
ink=base('Indigo',(.052,.105,.146),.65)
paper=base('Kertas kapas',(.84,.77,.61),.86)
def slab(name,x0,x1,y0,y1,z,h,mat,age,edge=0):
    return box(name,((x0+x1)/2,(y0+y1)/2,z+h/2),(x1-x0,y1-y0,h),mat,age,bevel=edge)

def wall(name,axis,fixed,a,b,bottom,top,finish=plaster):
    if b<=a:return
    def piece(label,za,zb,depth,mat,start,end=301):
        dim=(b-a,depth,zb-za) if axis=='x' else (depth,b-a,zb-za)
        center=((a+b)/2,fixed,(za+zb)/2) if axis=='x' else (fixed,(a+b)/2,(za+zb)/2)
        return box(label,center,dim,mat,start,end)
    courses=math.ceil((top-bottom)/.32)
    for i in range(courses):
        z=bottom+(top-bottom)*i/courses
        piece('Pasangan '+name,z,z+(top-bottom)/courses,.16,brick,54+z*7+(fixed+6)*.5,112)
    piece(name,bottom,top,.178,finish,112)

def window(axis,f,a,b,z0,z1,panes=3):
    def pt(s,z):return (s,f,z) if axis=='x' else (f,s,z)
    for k in range(panes):
        l=a+(b-a)*k/panes;r=a+(b-a)*(k+1)/panes
        mesh('Bidang kaca',[pt(l,z0),pt(r,z0),pt(r,z1),pt(l,z1)],[(0,1,2,3)],glass,144)
    for z in [z0,z1]:
        dim=(b-a,.074,.054) if axis=='x' else (.074,b-a,.054)
        box('Ambang kusen',pt((a+b)/2,z),dim,charcoal,141,bevel=.005)
    for k in range(panes+1):
        dim=(.047,.07,z1-z0) if axis=='x' else (.07,.047,z1-z0)
        box('Profil tegak',pt(a+(b-a)*k/panes,(z0+z1)/2),dim,charcoal,142,bevel=.004)

def openings(axis,f,a,b,holes,mat=plaster):
    pos=a
    for l,r,lo,hi,kind in holes:
        wall('Dinding',axis,f,pos,l,F,3.25,mat)
        if lo>F:wall('Parapet',axis,f,l,r,F,lo,mat)
        wall('Lintel',axis,f,l,r,hi,3.25,mat)
        if kind:window(axis,f,l,r,lo,hi,kind)
        pos=r
    wall('Dinding',axis,f,pos,b,F,3.25,mat)

def gable(x0,x1,y0,y1,base_z,rise,st,material,main=True):
    cx=(x0+x1)/2
    half=(x1-x0)/2
    for y in [y0,y1]:
        verts=[(x,yy,z) for yy in [y-.088,y+.088] for x,z in [(x0,base_z-.04),(x1,base_z-.04),(cx,base_z+rise)]]
        mesh('Timpani pelana',verts,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],material,st)
    for sign in [-1,1]:
        span=half+.39
        rooflen=(y1-y0)+.90
        angle=math.atan(rise/half)
        center=(cx+sign*span/2,(y0+y1)/2,base_z+rise-span/2*rise/half+.07)
        panel=box('Lis pelana',center,(span/math.cos(angle),rooflen,.13),soffit if main else wood,st)
        panel.rotation_euler.y=sign*angle
        # Each strip carries raised rolls, overlapping nose and a mapped clay surface.
        rows=math.ceil(rooflen/.23)
        for j in range(rows):
            vs=[];fs=[]
            n=math.ceil(span/.36)
            for i in range(n):
                for v in [0,.92,1]:
                    u=span*(i+v)/n
                    for k in range(9):
                        yy=y0-.45+rooflen*(j+k/8)/rows
                        vs.append((cx+sign*u,yy,base_z+rise-u*rise/half+.159+.044*(.5+.5*cos(k*pi/4))**1.6+v*.014))
                for l in range(2):
                    for k in range(8):
                        q=i*27+l*9+k;fs.append((q,q+1,q+10,q+9))
            mesh('Genteng sayap',vs,fs,tile,st+(j/rows*14 if main else 0))
    rod('Nok pelana',(cx,y0-.48,base_z+rise+.22),(cx,y1+.48,base_z+rise+.22),.10,clay[2],st+(14 if main else 0))

# Street and original neighborhood with distant roof silhouettes, fenced gardens and tree belts.
slab('Bumi',-110,110,-70,88,-.39,.31,dirt,1)
slab('Jalan',-100,100,-13.4,-4.5,-.12,.12,road,1)
slab('Bahu jalan',-100,100,-4.5,-3.8,-.10,.14,stone,1)
slab('Trotoar di seberang',-100,100,-15.0,-13.4,-.075,.11,stone,1)
verge=scan('Rumput tepian','brown_mud_leaves_01',1.4,(.145,.18,.068),.72,.45)
slab('Tepi jalan berumput',-100,100,-48,-15.0,-.078,.08,verge,1)
for j in range(28):
    x=-24+j*1.83
    if -13<x<9:continue
    plant('shrub_04',(x,-15.1+rng.uniform(-.46,.28),.012),rng.uniform(.36,.65),1)
for i in range(4):
    plant('tree_small_02',(8.6+i*6,-15.78,.02),3.8+i*.21,1)
for x in [-6.35,6.68]:
    for y in [-2.88,11.30]:rod('Patok',(x,y,.06),(x+.011,y,.55),.026,oak,1,99)
wire('Garis ukur',[(-6.35,-2.88,.39),(0,-2.88,.358),(6.68,-2.88,.38)],.006,linen,1,60)
for j in range(16):
    box('Bata persiapan',(-5.6+(j%4)*.32,-2.33+.18*((j//4)%2),.13+.17*(j//8)),(.307,.17,.16),brick,19,99,bevel=.008)
for i in range(-15,16):
    x=i*6.8
    if abs(i)>1 or i==0:
        rows=[(15.4,3.5)] if abs(i)<=1 else [(1.6,3.3),(15.4,3.5)]
    else:rows=[(15.4,3.5)]
    if abs(i)>4:rows=[(14,3.3)]
    for y,h in rows:
        xj=x+rng.uniform(-.45,.45);yj=y+rng.uniform(-.6,1.05);h+=rng.uniform(-.55,.82);w=rng.uniform(4.5,5.6)
        finish=rng.choice([dirty,oldpaint,plaster,brick])
        slab('Rumah sekitar',xj-w/2,xj+w/2,yj,yj+5.6,0,h,finish,1)
        # Solid hipped tile roof plus rafters and concrete eave.
        verts=[(xj+u,yj+v,h+z) for u,v,z in [(-w/2-.35,-.45,0),(w/2+.35,-.45,0),(w/2+.35,6,0),(-w/2-.35,6,0),(-w*.27,2.6,1.18),(w*.27,2.6,1.18)]]
        mesh('Limas kampung',verts,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tile)
        slab('Lis atap tetangga',xj-w/2-.35,xj+w/2+.35,yj-.45,yj+6,h-.1,.10,wood,1)
        for dx in [-w*.29,w*.25]:
            box('Bingkai tetangga',(xj+dx,yj-.045,1.5),(1.15,.13,1.36),wood)
            box('Daun jendela',(xj+dx,yj-.12,1.5),(1.02,.03,1.22),ink)
            for k in range(7):box('Jalusi',(xj+dx,yj-.16,.98+k*.17),(1.01,.053,.058),oak)
        if abs(i)<6:plant('tree_small_02',(xj+w*.60,yj-.9,.01),rng.uniform(2.5,4.9),1)
for i in range(36):
    plant('tree_small_02',(-66+i*3.8,22+rng.uniform(-1,12),-.06),rng.uniform(4,9),1)
for x in [-7.3,7.45]:
    slab('Pagar persil',x-.10,x+.10,-2.9,12.6,.02,1.52,dirty,1)
slab('Tembok belakang',-7.4,7.55,12.4,12.6,.02,1.95,oldpaint,1)
for x in [-5.8,-.9,1.9,5.9]:
    for y in [1.4,4.8,8.2,10.8]:
        st=17+(x+6)*.4+y*.5
        box('Poer',(x,y,.05),(.62,.65,.22),concrete,st)
        for dx in [-.052,.052]:rod('Stek',(x+dx,y,.07),(x+dx,y,1.1),.012,rust,st+2,57)
        box('Kolom',(x,y,1.66),(.18,.18,3.18),concrete,st+15,112)
for x0,x1 in [(-5.8,-.9),(1.9,5.9)]:
    slab('Sloof',x0,x1,1.4,10.8,-.01,.195,grout,39)
    flooring('Lantai',x0,x1,1.4,10.8,.191,.75,sand,118)
    slab('Plafon',x0,x1,1.4,10.8,3.21,.08,soffit,116)
    for x in [x0,x1]:box('Balok cincin',(x,6.1,3.15),(.18,9.48,.20),concrete,56,112)
    gable(x0,x1,1.4,10.8,3.25,1.30 if x0<0 else 1.05,94 if x0<0 else 99,plaster)
wall('Barat luar','y',-5.8,1.4,10.8,F,3.25)
wall('Dinding dapur','x',10.8,-5.8,-.9,F,3.25)
openings('x',1.4,-5.8,-.9,[(-5.17,-3.15,.78,2.62,2),(-2.73,-1.4,F,2.66,0)])
openings('y',-.9,1.4,10.8,[(1.84,4.92,F,2.77,3),(5.18,6.56,F,2.77,0),(6.72,9.6,.54,2.77,3)])
openings('x',1.4,1.9,5.9,[(2.55,5.23,1.65,2.68,3)],sage)
openings('y',5.9,1.4,10.8,[(2.01,3.23,1.1,2.6,2),(5.38,7.11,1.07,2.6,2),(8.95,10.05,2.03,2.74,2)])
for y in [4.8,8.2,10.8]:wall('Testata','x',y,1.9,5.9,F,3.25,sage if y==4.8 else plaster)
openings('y',1.9,1.4,10.8,[(1.72,2.67,F,2.52,0),(3.14,4.37,.86,2.67,2),(5.10,6.05,F,2.52,0),(6.54,7.87,.86,2.67,2),(8.48,9.43,F,2.52,0)])
# Sliding entrance parks against the masonry beside the opening.
box('Rel atas pintu depan',(-2.79,1.29,2.65),(2.85,.075,.065),charcoal,145)
box('Pintu geser kayu',(-3.37,1.25,1.43),(1.29,.054,2.46),oak,145,bevel=.018)
for j in range(13):
    box('Profil daun depan',(-3.96+j*.097,1.217,1.43),(.014,.012,2.36),walnut,145,bevel=.003)
rod('Tarikan pintu depan',(-2.87,1.173,1.07),(-2.87,1.173,1.39),.016,steel,145)
window('y',-.806,3.80,5.18,F,2.77,1)
# Open door leaves parked inside each bedroom and bathroom, with visible levers.
for y in [1.72,5.10,8.48]:
    box('Daun pintu kamar',(2.39,y+.02,1.36),(.94,.049,2.30),oak,145,bevel=.012)
    box('Gagang pintu',(2.75,y+.069,1.16),(.15,.065,.027),steel,146,bevel=.007)
# Covered outdoor circulation and open garden access.
slab('Teras depan',-5.95,1.92,-.96,1.42,0,.19,stone,126)
slab('Selasar',.81,1.91,1.4,9.10,0,.195,stone,126)
slab('Jembatan ke meja makan',-.92,.83,5.28,6.48,0,.195,stone,127)
for x in [.88]:
    for y in [1.47,4.83,8.18]:
        box('Tiang selasar',(x,y,1.49),(.075,.075,2.62),charcoal,133)
slab('Atap selasar',.63,2.10,1.28,9.05,2.85,.13,oak,135)
slab('Kanopi teras',-6.10,1.99,-1.10,1.55,2.88,.16,soffit,135)
for x in [-5.79,-.85,1.82]:box('Tiang teras',(x,-.83,1.56),(.13,.13,2.75),clay[0],134)
# Terracotta screen with real openings and alternating recessed dividers.
for row in range(11):
    for col in range(12):
        x=-5.76+.395*col;y=-.84;z=F+.237*row
        m=clay[(row*5+col*7)%4];a=148+row*.62+col*.35
        box('Roster alas',(x+.194,y,z+.024),(.383,.19,.045),m,a,bevel=.007)
        box('Roster sisi',(x+.019,y,z+.139),(.036,.19,.203),m,a,bevel=.005)
        if (col+row)%2==0:
            diag=box('Sirip diagonal',(x+.198,y+.022,z+.139),(.037,.13,.258),m,a,bevel=.004);diag.rotation_euler.y=.54
box('Bingkai roster',(-3.41,-.84,2.81),(4.82,.22,.12),clay[0],160)
# Carport with weatherproof sheet, graphite fascia and a slatted timber underside.
slab('Paving carport',1.9,5.98,-3.78,1.4,-.012,.12,grout,165)
flooring('Pavers',1.90,5.98,-3.78,1.40,.11,.58,stone,166)
for x in [2.02,5.88]:
    for y in [-3.27,1.28]:box('Kaki kanopi',(x,y,1.44),(.104,.104,2.69),charcoal,161)
slab('Kanopi carport',1.87,6.04,-3.43,1.52,2.78,.13,charcoal,162)
for j in range(26):box('Reng carport',(3.96,-3.33+j*.188,2.755),(4.05,.077,.09),oak,163+j*.1)
slab('Kerikil taman',-.9,.81,1.4,10.79,-.015,.125,gravel,169)
slab('Tanah depan',-6.76,-.88,-3.45,-1.03,-.02,.13,dirt,167)
for j in range(6):
    slab('Tapak pendekatan',-.69,1.58,-3.68+j*.47,-3.29+j*.47,.035,.10,sand,166+j)
for x,y,h,name in [(-5.22,-2.06,2.36,'tree_small_02'),(-.05,4.14,3.2,'tree_small_02'),(-.10,8.12,2.42,'tree_small_02')]:
    plant(name,(x,y,.11),h,180+y*.31)
for j in range(33):
    x=rng.uniform(-6.48,-1.32);y=rng.uniform(-3.17,-1.24)
    plant(['fern_02','shrub_04','shrub_02'][j%3],(x,y,.11),rng.uniform(.23,.68),168+j*.34)
for j in range(20):
    y=1.61+j*.455
    if 5.10<y<6.7 or y>8.88:continue
    plant(['fern_02','shrub_04'][j%2],(rng.uniform(-.72,.44),y,.115),rng.uniform(.27,.56),175+j*.39)
for x,y,z,h in [(-1.22,.28,.19,.98),(1.26,7.94,.198,.49),(-4.78,8.91,F,.77)]:
    plant('potted_plant_04',(x,y,z),h,178)

def furniture(name,loc,size,mat,rounding=.015):
    return box(name,loc,size,mat,151,bevel=rounding)
def lathe(name,x,y,z,profile,mat,rx=1,ry=1):
    return bowl(name,x,y,z,profile,mat,rx,ry,151)
def bar(name,a,b,r,mat):return rod(name,a,b,r,mat,151)
def tube(name,pts,r,mat):return wire(name,pts,r,mat,151)
def vessel(x,y,z,r,h,mat):
    lathe('Grès tourné',x,y,z,[(.01,0),(.66*r,0),(.78*r,h*.08),(r,h*.46),(.78*r,h*.76),(.46*r,h*.85),(.42*r,h),(.35*r,h),(.35*r,.91*h)],mat)
def cup(x,y,z):
    lathe('Cangkir',x,y,z,[(.018,0),(.037,.002),(.051,.085),(.046,.087),(.033,.012)],ceramic)
    tube('Telinga cangkir',[(x+.046,y,z+.071),(x+.076,y,z+.066),(x+.071,y,z+.033),(x+.043,y,z+.030)],.006,ceramic)
def table(x,y,z,w,d,mat):
    furniture('Daun meja',(x,y,z),(w,d,.07),mat,.033)
    for dx in [-1,1]:
        for dy in [-1,1]:
            bar('Kaki meja',(x+dx*w*.412,y+dy*d*.402,F),(x+dx*w*.37,y+dy*d*.35,z-.03),.034,walnut)
def chair(x,y,orient):
    # Coordinates are local to the seat, +Y is the back.
    def p(u,v,z):return (x+cos(orient)*u-sin(orient)*v,y+sin(orient)*u+cos(orient)*v,z)
    for u in [-.20,.20]:
        for v in [-.19,.19]:bar('Kaki kursi',p(u*1.10,v*1.13,F),p(u,v,.66 if v<0 else 1.05),.024,walnut)
    for name,v,z,dim,mat in [('Dudukan',0,.653,(.47,.46,.076),oak),('Sandaran',.197,.935,(.465,.057,.205),oak)]:
        ob=furniture(name,p(0,v,z),dim,mat,.036);ob.rotation_euler.z=orient
def book(x,y,z,w,d,color,angle=0):
    for dz,th,mat in [(0,.007,color),(.017,.027,paper),(.033,.006,color)]:
        ob=furniture('Buku jilid',(x,y,z+dz),(w,d,th),mat,.002);ob.rotation_euler.z=angle
def pendant(x,y,z,r):
    bar('Kabel liontin',(x,y,z+.25),(x,y,3.215),.005,charcoal)
    lathe('Diffuser opal',x,y,z+.042,[(.012,0),(.071,.03),(.081,.07),(.066,.128),(.029,.15)],warm)
    for i in range(36):
        a=i*2*pi/36
        tube('Anyam tudung',[(x+rr*cos(a+da),y+rr*sin(a+da),z+h) for rr,h,da in [(r*.74,0,0),(r,.095,.065),(r*.83,.175,.11),(r*.18,.26,.17)]],.005,oak)
    for rr,h in [(r*.74,.003),(r*.98,.094),(r*.17,.26)]:
        lathe('Gelang tudung',x,y,z+h,[(rr,-.004),(rr+.004,.003),(rr,.008)],walnut)
    area('Liontin menyala',(x,y,z+.02),(x,y,F),68,(1,.70,.43),.43,151)
def art(x,y,z,w,h,axis,idx):
    # Original relief print: stacked ink, paper, sun and layered wave silhouettes.
    def shape(name,pts,mat,front):
        verts=[(x+u,y-front,z+v) if axis=='x' else (x+front,y+u,z+v) for u,v in pts]
        mesh(name,verts,[tuple(range(len(verts)))],mat,151)
    def rect(m,a,b,f):
        shape('Bidang cetak',[(-a,-b),(a,-b),(a,b),(-a,b)],m,f)
    rect(walnut,w*.5,h*.5,0);rect(paper,w*.473,h*.478,.008)
    u0=.13*w*cos(idx);v0=h*.12
    shape('Matahari',[(u0+w*.16*cos(a*pi/32),v0+w*.16*sin(a*pi/32)) for a in range(64)],clay[1],.012)
    for j,m in enumerate([sage,ink,clay[0]]):
        points=[(-w*.39,-h*.39),(w*.39,-h*.39)]+[(w*(.39-.78*i/44),h*(-.09-.093*j+.087*cos(i/44*pi*1.5+j+idx))) for i in range(45)]
        shape('Bukit cukil',points,m,.014+j*.002)
def textile(x,y,z,w,d,mat):
    # Duvet with a rolled hem, drape at either side and shallow irregular folds.
    vs=[];fs=[]
    for i in range(47):
        u=i/46*2-1
        for j in range(32):
            v=j/31
            side=max(0,(abs(u)-.92)/.08)
            end=max(0,(.032-v)/.032)
            px=x+u*w/2-side*.021*(1 if u>0 else -1)
            py=y+(v-.5)*d+.014*sin(10*u)*v**6
            pz=z-.135*side**1.7-.102*end+.010*sin(16*u+4*v)*cos(4*v)+.011*sin(36*u-5*v)
            vs.append((px,py,pz))
    for i in range(46):
        for j in range(31):
            a=i*32+j;fs.append((a,a+32,a+33,a+1))
    ob=mesh('Selimut jatuh',vs,fs,mat,151)
    for p in ob.data.polygons:p.use_smooth=True
    mod=ob.modifiers.new('Tepi','SOLIDIFY');mod.thickness=.007
    for j in [28,30]:
        tube('Setik',[(vs[i*32+j][0],vs[i*32+j][1],vs[i*32+j][2]+.004) for i in range(0,47,2)],.0026,linen)
def soft(name,x,y,z,w,d,h,mat,tilt=0):
    # Rounded superellipsoid cushion with piped perimeter.
    vs=[];fs=[]
    def power(a,p):return math.copysign(abs(a)**p,a)
    for j in range(21):
        b=(j/20-.5)*pi
        for i in range(48):
            a=i*pi/24
            vs.append((w/2*power(cos(a),.46)*power(cos(b),.51),d/2*power(sin(a),.46)*power(cos(b),.51),h/2*power(sin(b),.63)))
    for j in range(20):
        for i in range(48):
            a=j*48+i;b=j*48+(i+1)%48;fs.append((a,b,b+48,a+48))
    ob=mesh(name,vs,fs,mat,151);ob.location=(x,y,z);ob.rotation_euler.x=tilt
    for p in ob.data.polygons:p.use_smooth=True
    return ob
# Family room: upholstered sofa on the west wall, woven rug, coffee table and relief prints.
furniture('Rangka sofa',(-5.15,3.69,.57),(.92,2.84,.35),throw,.09)
for y in [2.33,5.04]:soft('Lengan sofa',-5.12,y,.78,.96,.18,.44,throw)
for j in range(3):
    y=2.81+j*.87
    soft('Dudukan sofa',-4.99,y,.775,.72,.84,.22,cushion)
    ob=soft('Bantal sandar',-5.46,y,1.03,.26,.84,.67,throw);ob.rotation_euler.y=-.12
for j in range(2):
    ob=soft('Bantal aksen',-5.23,2.62+1.98*j,1.03,.19,.46,.44,linen if j else clay[1]);ob.rotation_euler.x=(-1)**j*.2
for y in [2.5,4.85]:
    for x in [-5.48,-4.81]:bar('Kaki sofa',(x,y,F),(x,y,.48),.038,walnut)
furniture('Tikar',(-3.83,3.69,.214),(2.50,3.03,.023),linen)
for j in range(47):
    for side in [-1,1]:bar('Jumbai',(-5.0+j*.052,3.69+side*1.51,.221),(-5.0+j*.052,3.69+side*(1.56+.012*sin(j)),.212),.0045,linen)
table(-3.78,3.72,.61,.77,1.29,oak);book(-3.73,3.84,.654,.31,.22,ink,.16);cup(-3.79,3.38,.649)
for i in range(2):art(-5.693,3.01+i*1.29,1.97,.96,1.29,'y',i+1)
pendant(-4.07,4.45,2.54,.28)
# Dining: four chairs face a solid timber oval-edged table.
table(-3.38,7.24,.955,1.18,1.76,oak)
for dx in [-1,1]:
    for dy in [-.44,.44]:chair(-3.38+dx*.84,7.24+dy,-dx*pi/2)
vessel(-3.36,7.27,1.0,.106,.28,ceramic)
for i in range(7):
    x=-3.36+.14*cos(i);y=7.27+.12*sin(i)
    tube('Cabang dalam vas',[(-3.36,7.27,1.21),(x,y,1.50),(x+.08*cos(i),y+.08*sin(i),1.68+.08*cos(i))],.0036,walnut)
    for s in [-1,1]:
        ob=soft('Daun ranting',x+.016*s,y,1.50+.04*s,.065,.024,.015,throw);ob.rotation_euler.y=.43*s
pendant(-3.38,7.24,2.36,.36)
for x,y in [(-3.63,6.64),(-3.13,7.84)]:
    lathe('Piring makan',x,y,1,[(.001,0),(.118,.001),(.151,.021),(.14,.025),(.096,.009)],ceramic);cup(x+.20,y,1)
# Kitchen fronts and actual recessed sink. Made for a pan from refrigerator to the stove.
for i in range(5):
    x=-4.64+i*.73
    furniture('Badan kabinet',(x,10.35,.625),(.727,.69,.85),sage)
    for j in range(2):
        furniture('Laci berlis',(x,9.991,.445+.385*j),(.70,.039,.376),sage)
        furniture('Tarikan',(x,9.957,.55+.385*j),(.18,.035,.020),steel,.005)
slab('Meja kompor',-4.995,-3.85,9.965,10.70,1.05,.064,sand,151)
slab('Meja persiapan',-3.14,-1.33,9.965,10.70,1.05,.064,sand,151)
for ya,yb in [(9.965,10.12),(10.55,10.70)]:slab('Bibir bak',-3.85,-3.14,ya,yb,1.05,.064,sand,151)
# Lower the sink cabinet top inside the aperture with a metallic recessed bowl.
for o in list(sc.objects):
    if o.name.startswith('Badan kabinet') and -4.1<o.location.x<-3.0:o.scale.z=.82;o.location.z-=.0765
lathe('Bak cuci',-3.495,10.335,.934,[(.010,0),(.23,.014),(.33,.176),(.357,.185),(.365,.177)],steel,1.04,.64)
# Fill the four corners of the rectangular cutout with a radiused steel insert.
vs=[];fs=[]
for i in range(96):
    a=2*pi*i/96;c=cos(a);sn=sin(a)
    t=min(.357/max(abs(c),1e-9),.216/max(abs(sn),1e-9))
    vs.append((-3.495+c*t,10.335+sn*t,1.117))
    vs.append((-3.495+.338*c,10.335+.207*sn,1.118))
for i in range(96):
    j=2*i;k=2*((i+1)%96);fs.append((j,k,k+1,j+1))
mesh('Dek stainless beradius',vs,fs,steel,151)
furniture('Palang depan kabinet',(-3.16,9.999,1.033),(3.63,.060,.055),sage,.003)
tube('Kran leher angsa',[(-3.49,10.60,1.115),(-3.49,10.60,1.40),(-3.49,10.52,1.48),(-3.49,10.38,1.46),(-3.49,10.35,1.40)],.016,steel)
furniture('Kompor tanam',(-2.09,10.31,1.128),(.97,.54,.031),charcoal)
for x in [-2.32,-1.85]:
    lathe('Tungku',x,10.34,1.147,[(.08,0),(.137,.016),(.135,.026),(.083,.029)],iron)
    for j in range(4):bar('Penyangga panci',(x+.07*cos(j*pi/2),10.34+.07*sin(j*pi/2),1.19),(x+.153*cos(j*pi/2),10.34+.153*sin(j*pi/2),1.19),.011,iron)
lathe('Panci enamel',-2.32,10.34,1.20,[(.10,0),(.135,.012),(.15,.16),(.157,.17),(.152,.18),(.025,.202)],sage)
for s in [-1,1]:furniture('Kuping panci',(-2.32+s*.17,10.34,1.34),(.09,.039,.025),walnut)
for i in range(16):
    for j in range(3):
        furniture('Tegel backsplash',(-4.87+i*.226,10.692,1.23+j*.188),(.221,.029,.181),ceramic,.006)
furniture('Rak bumbu',(-3.86,10.51,1.91),(2.20,.33,.048),oak)
for k in range(6):
    vessel(-4.78+k*.22,10.48,1.935,.056+k%2*.012,.12+k%3*.034,[ceramic,amber,sage][k%3])
for x in [-2.52,-1.65]:
    furniture('Kabinet atas',(x,10.52,2.35),(.85,.37,.75),oak)
    furniture('Profil kabinet atas',(x,10.32,2.35),(.81,.028,.71),oak)
furniture('Pengisap asap',(-2.06,10.40,1.936),(1.01,.51,.088),steel)
furniture('Kulkas',(-5.30,10.22,1.15),(.79,.86,1.90),steel,.048)
for z,h in [(.59,.73),(1.54,1.12)]:furniture('Pintu kulkas',(-5.30,9.762,z),(.74,.073,h),sage,.029)
for z in [.77,1.30]:bar('Gagang kulkas',(-5.0,9.698,z-.13),(-5.0,9.698,z+.13),.014,steel)
board=furniture('Talenan',(-4.42,10.617,1.34),(.32,.038,.44),oak,.035);board.rotation_euler.x=-.10
cup(-4.52,10.22,1.118)
# Two distinct bedrooms. The second also serves as a study.
def bed(x,head,width,mat):
    y=head-1.02
    furniture('Landasan ranjang',(x,y,.405),(width+.12,2.11,.32),walnut,.061)
    furniture('Kasur',(x,y,.596),(width,2.04,.25),sheets,.082)
    furniture('Kepala ranjang',(x,head+.003,.897),(width+.12,.10,.99),oak,.048)
    for i in range(round(width/.10)):
        xx=x-width*.46+i*.098
        furniture('Alur kepala ranjang',(xx,head-.055,.994),(.012,.012,.66),walnut,.004)
    textile(x,y-.26,.767,width+.20,1.75,mat)
    for dx in ([-.41,.41] if width>1.4 else [0]):
        soft('Bantal tidur',x+dx,head-.345,.808,.70,.46,.19,sheets,.12)
def reading(x,y):
    table(x,y,.67,.50,.52,oak)
    lathe('Dasar lampu',x,y,.708,[(.096,0),(.098,.016),(.053,.034),(.034,.22)],sage)
    lathe('Kap linen',x,y,.907,[(.132,0),(.136,.008),(.084,.178),(.077,.178)],linen)
    lamp('Lampu baca',(x,y,1.014),21,(1,.68,.39),.088,151)
def wardrobe(x,y,w):
    furniture('Lemari pakaian',(x,y,1.36),(w,.53,2.32),oak,.022)
    for k in [-1,1]:
        furniture('Daun lemari',(x+k*w*.247,y-.278,1.36),(w*.48,.035,2.25),sage)
        bar('Pegangan lemari',(x+k*.052,y-.315,1.20),(x+k*.052,y-.315,1.46),.010,steel)
bed(4.25,4.61,1.70,throw);reading(5.47,4.24)
wardrobe(2.60,4.41,1.06)
art(4.27,4.701,2.06,.98,.78,'x',5)
bed(4.93,7.99,1.07,ink)
table(3.03,7.64,.985,1.61,.66,oak);chair(3.13,7.02,pi)
furniture('Rak buku',(3.04,7.975,1.85),(1.53,.25,.046),oak)
for j in range(9):
    h=.15+.065*abs(sin(j*2))
    furniture('Buku belajar',(2.48+j*.062,7.945,1.875+h/2),(.054,.143,h),[ink,linen,sage,clay[2]][j%4],.003)
book(2.83,7.57,1.025,.32,.23,clay[0],-.15);cup(3.52,7.70,1.025)
art(4.83,8.096,1.93,.68,.92,'x',3)
# Bathroom in one room: shower, WC, vanity, mirror, towel, fittings and drain.
for j in range(12):
    for k in range(9):
        x=2.09+j*.328;z=.325+k*.246
        furniture('Keramik mandi',(x,10.691,z),(.323,.039,.242),teal if j>7 else cream,.004)
for j in range(9):
    for k in range(8):
        furniture('Dado berubin',(5.792,8.40+j*.275,.32+k*.245),(.031,.268,.24),teal,.005)
furniture('Vanity',(2.92,10.42,.744),(1.21,.47,.63),oak,.019)
furniture('Meja wastafel',(2.92,10.40,1.082),(1.26,.54,.06),sand)
lathe('Wastafel keramik',2.91,10.38,1.113,[(.05,0),(.145,.006),(.22,.084),(.239,.13),(.23,.136),(.198,.104),(.125,.026),(.013,.021)],ceramic,1.19,.89)
tube('Kran wastafel',[(3.22,10.55,1.115),(3.22,10.55,1.38),(3.16,10.50,1.40),(3.08,10.48,1.36)],.013,steel)
mirror=base('Perak cermin',(.87,.90,.89),.025,1)
lathe('Kloset',4.08,10.22,F,[(.143,0),(.158,.04),(.126,.18),(.197,.31),(.211,.394),(.206,.413),(.167,.421),(.141,.377),(.098,.29),(.029,.23)],ceramic,.97,1.30)
furniture('Tangki WC',(4.08,10.52,.778),(.40,.167,.41),ceramic,.062)
furniture('Tombol flush',(4.08,10.50,.986),(.08,.03,.009),steel)
bar('Tiang rain shower',(5.32,10.61,1.22),(5.32,10.61,2.52),.014,steel)
tube('Leher pancuran',[(5.32,10.61,2.47),(5.32,10.60,2.56),(5.32,10.30,2.57),(5.32,10.27,2.50)],.018,steel)
lathe('Pancuran',5.32,10.27,2.465,[(.024,0),(.129,.001),(.134,.027),(.05,.047)],steel)
for x in [5.19,5.44]:bar('Kenop',(x,10.68,1.34),(x,10.59,1.34),.043,steel)
slab('Rak sabun',5.54,5.77,9.66,10.00,1.37,.037,oak,151)
for i in range(2):vessel(5.64,9.75+i*.14,1.41,.038,.175-i*.03,sage if i else amber)
bar('Rel handuk',(5.75,8.75,1.36),(5.75,9.45,1.36),.016,steel)
furniture('Handuk tergantung',(5.728,9.12,1.12),(.051,.45,.49),linen,.024)
furniture('Strip drain',(5.39,10.04,.205),(.53,.085,.010),steel,.004)
for i in range(12):furniture('Lubang drain',(5.156+i*.041,10.04,.211),(.012,.051,.003),black,.001)
# Laundry at the end of the gallery; upper shelving, folded towels and front-loader.
slab('Ceruk cuci',-.89,1.9,9.10,10.9,.01,.19,stone,126)
slab('Penutup ceruk',-.90,1.92,9.05,10.94,2.85,.13,soffit,135)
wall('Ujung cuci','x',10.83,-.90,1.90,F,2.88)
furniture('Mesin cuci',(.02,10.36,.66),(.74,.69,.92),ceramic,.046)
def disc_y(name,x,y,z,r,mat):
    vs=[(x+r*cos(i*pi/48),y,z+r*sin(i*pi/48)) for i in range(96)]
    return mesh(name,vs,[tuple(range(96))],mat,151)
for r,y,m in [(.269,10.003,steel),(.222,9.998,charcoal),(.183,9.992,ink)]:disc_y('Jendela mesin',.019,y,.655,r,m)
disc_y('Selektor',.23,9.99,1.013,.048,steel)
furniture('Panel program',(-.16,10.009,1.01),(.245,.018,.058),ink)
table(.98,10.37,1.15,.91,.68,oak)
furniture('Rak cuci',(.35,10.55,1.76),(2.04,.33,.053),oak)
for i in range(4):soft('Handuk lipat',.82,10.54,1.818+.065*i,.51,.26,.08,[linen,throw,sheets][i%3])
for i in range(3):vessel(-.38+i*.17,10.53,1.79,.063,.21+.061*(i%2),[ceramic,amber,sage][i])
# Bench, outdoor sconce and bicycle give scale to the approach and covered parking.
table(-4.11,.38,.64,1.74,.47,oak)
for i in range(2):soft('Alas bangku',-4.53+.82*i,.38,.705,.75,.38,.08,throw)
def bike(x,y,z):
    # Bicycle in the YZ plane, two spoked wheels, diamond frame and handlebars.
    for yy in [y-.53,y+.53]:
        for rad,rr,mat in [(.322,.027,black),(.291,.009,al)]:
            pts=[(x,yy+rad*cos(i*pi/16),z+.35+rad*sin(i*pi/16)) for i in range(33)]
            tube('Roda sepeda',pts,rr,mat)
        for k in range(16):bar('Jari-jari',(x+.012,yy,z+.35),(x,yy+.287*cos(k*pi/8),z+.35+.287*sin(k*pi/8)),.0023,steel)
    pts=[(y-.53,.35),(y-.17,.37),(y-.26,.78),(y+.29,.78),(y+.53,.35)]
    for i,j in [(0,1),(1,2),(0,2),(2,3),(1,3),(3,4)]:
        bar('Rangka sepeda',(x,*[pts[i][0],z+pts[i][1]]),(x,pts[j][0],z+pts[j][1]),.018,sage)
    bar('Tiang jok',(x,y-.26,z+.77),(x,y-.30,z+.91),.014,steel)
    soft('Jok sepeda',x,y-.30,z+.91,.15,.23,.065,walnut)
    tube('Setang',[(x-.22,y+.30,z+.91),(x,y+.35,z+.87),(x+.22,y+.30,z+.91)],.014,steel)
    bar('Stem',(x,y+.29,z+.78),(x,y+.35,z+.87),.02,charcoal)
bike(5.54,-.45,.12)
for x,y,z in [(-5.47,.97,2.42),(-.58,-.73,2.49),(2.33,1.24,2.37),(1.76,6.8,2.44)]:
    furniture('Rumah lampu',(x,y,z),(.17,.15,.30),charcoal,.018)
    furniture('Lensa opal',(x,y-.081,z),(.119,.012,.211),warm,.008)
    area('Sconce teras',(x,y-.16,z-.05),(x,y-.88,.35),46,(1,.64,.35),.33,153)
for name,x,y,z,w in [('Keluarga',-2.4,4.12,2.83,220),('Makan',-2.30,7.24,2.95,155),('Dapur',-3.33,9.38,2.96,166),('Utama',3.34,2.32,2.82,165),('Belajar',3.36,5.66,2.82,165),('Mandi',3.49,9.02,2.90,154),('Cuci',.53,9.34,2.63,90)]:
    area('Isi '+name,(x,y,z),(x+.30,y+.77,.62),w,(1,.89,.75),1.57,150)
for x in [-3.82,4.06]:area('Grazing fasad',(x,-.1,2.40),(x,1.4,3.63),95,(1,.60,.30),.80,154)



# The neighborhood continues behind the first houses, including across the drone's high sightline.
for row in range(5):
    y=24.1+row*8.4
    for col in range(-8,9):
        x=col*7.1+(row%2)*2.85+rng.uniform(-.55,.55)
        yy=y+rng.uniform(-1.0,1.0);w=rng.uniform(4.45,6.50);d=rng.uniform(4.3,6.2)
        h=rng.uniform(2.85,4.38)+(1.83 if (col+2*row)%6==0 else 0)
        m=[dirty,sage,plaster,oldpaint,brick][(col+row)%5]
        slab('Rumah gang belakang',x-w/2,x+w/2,yy,yy+d,0,h,m,1)
        slope=rng.uniform(.94,1.66)
        vs=[(x+u,yy+v,h+z) for u,v,z in [(-w/2-.32,-.40,0),(w/2+.32,-.40,0),(w/2+.32,d+.40,0),(-w/2-.32,d+.40,0),(-w*.32,d*.5,slope),(w*.32,d*.5,slope)]]
        mesh('Atap kampung belakang',vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tile if (col-row)%3 else oldpaint)
        for dx in [-w*.25,w*.16]:
            box('Jendela gang belakang',(x+dx,yy-.035,h-.99),(.86,.076,1.09),ink)
            box('Ambang gang belakang',(x+dx,yy-.099,h-1.55),(.98,.17,.072),soffit)
        if (col+row)%3==0:plant('shrub_02',(x+w*.51,yy+.91,.01),rng.uniform(2.3,3.9),1)
# A shallow planted ridge breaks the upper contour of the physical ground.
vs=[];fs=[]
for j in range(4):
    for k in range(85):
        x=-168+k*4.0;z=(1.1+.88*sin(x*.085)+1.4*cos(x*.032))*j*.72+j*.35
        vs.append((x,65+j*8.1,z))
for j in range(3):
    for k in range(84):
        a=j*85+k;fs.append((a,a+1,a+86,a+85))
mesh('Kontur kebun belakang',vs,fs,verge)
for k in range(94):
    x=-138+k*3.02
    plant('shrub_04',(x,77+rng.uniform(-1,2.5),1.18+.86*sin(x*.085)+1.26*cos(x*.032)),rng.uniform(3.7,6.7),1)
# Modest stepped wall at the front garden, service gates next door and street-side planting.
slab('Dinding taman depan',-6.80,-4.31,-3.53,-3.32,.08,.51,plaster,168)
slab('Kop taman depan',-6.85,-4.27,-3.56,-3.29,.59,.071,clay[1],169,.012)
for x in [-9.10,9.61]:
    slab('Taman tetangga',x-1.48,x+1.48,-2.90,.60,.01,.17,gravel,1)
    slab('Pagar tetangga depan',x-1.5,x+1.51,-3.02,-2.89,0,.58,oldpaint,1)
    for j in range(15):
        box('Pagar kayu tetangga',(x-1.36+j*.193,-2.94,.91),(.061,.082,.69),wood)
    plant('shrub_04',(x,-1.03,.18),1.67,1)
for j in range(18):
    x=-6.94+(j%3)*.19; y=-2.8+(j//3)*.87
    plant('fern_02',(x,y,.08),rng.uniform(.35,.72),184)
# Visible joinery, storm drainage, garden edges and roof ventilation.
for cx,cy in [(-3.35,1.4),(3.90,1.4)]:
    furniture('Reces ventilasi',(cx,cy-.104,3.62),(1.52,.034,.31),walnut,.015)
    for j in range(5):
        louvre=box('Kisi angin bubungan',(cx,cy-.142,3.49+.061*j),(1.45,.058,.038),clay[1],146,bevel=.003)
        louvre.rotation_euler.x=-.24
for x in [-5.82,-.88,1.88,5.90]:
    rod('Talang jatuh',(x,10.91,.21),(x,10.91,3.19),.041,charcoal,145)
for j in range(16):
    x=-6.45+j*.352
    box('Kanstin taman',(x,-3.52,.102),(.346,.14,.18),stone,169,bevel=.01)
for x in [-5.8,6.1,-12.7,13.4]:
    box('Besi inlet',(x,-4.57,.008),(.70,.33,.016),charcoal)
    for j in range(13):box('Bilah drain jalan',(x-.32+j*.054,-4.57,.022),(.021,.30,.026),steel,bevel=.003)
# Irregular leaf litter and a second verge break the asphalt at street level.
leaf=base('Daun gugur',(.21,.12,.056),.87)
for j in range(210):
    x=rng.uniform(-18,18);y=-4.51-rng.expovariate(1.38)
    w=rng.uniform(.012,.029);l=rng.uniform(.034,.085);ang=rng.uniform(-pi,pi)
    pts=[(x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z) for u,v,z in [(-l,0,.011),(0,-w,.012),(l*.81,0,.016),(0,w,.020),(0,0,.026)]]
    mesh('Daun tersapu',pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],leaf)
for i in range(3):
    plant('tree_small_02',(-9.13-i*5,-3.5+rng.uniform(-.15,.26),.04),4.8+.41*i,1)
    plant('tree_small_02',(9.68+i*5,-2.45,.04),4.0+.32*i,1)
for i in range(95):
    plant('tree_small_02',(-81+i*1.72,30+rng.uniform(-2.5,9.0),-.04),rng.uniform(5.0,11.7),1)
# Raise the far canopy in uneven groups to break up the distant sightline.
for i in range(41):
    plant('tree_small_02',(-72+i*3.6,41+rng.uniform(-3,4),0),9.1+2.4*sin(i*.43)+rng.uniform(-1.1,1.6),1)
for j in range(3):
    x=-3.16+j*1.39
    lamp('Aksen tanaman',(x,-2.16,.31),16,(1,.59,.30),.13,184)
for i in range(47):
    plant('shrub_02',(-66+i*2.86,27+rng.uniform(-1.6,2.2),0),rng.uniform(2.3,4.8),1)
# A low ottoman of woven cane, task light, counter utensils and real glass porthole highlights.
rugmat=scan('Tikar pandan bertekstur','weathered_planks',.58,(.30,.194,.108),.82,.13)
sc.objects['Tikar'].data.materials[0]=rugmat
for j in range(5):
    for side in [-1,1]:
        furniture('Garis tenun',(-3.83,3.69+side*(1.31+j*.032),.228),(2.435,.013,.002),[walnut,sheets,throw][j%3],.001)
# Drapery with an undulating selvage catches daylight in the master bedroom.
for pos in [2.01,3.08]:
    vs=[];fs=[]
    for j in range(3):
        for k in range(41):
            u=k/40
            vs.append((5.72-.046*cos(u*pi*8)-.010*sin(j+u),pos+u*.165, .50+1.13*j+.009*cos(u*pi*8)))
    for j in range(2):
        for k in range(40):
            a=j*41+k;fs.append((a,a+1,a+42,a+41))
    curtain=mesh('Voilage',vs,fs,sheets,151)
    for poly in curtain.data.polygons:poly.use_smooth=True
tube('Rel gorden',[(5.70,1.97,2.78),(5.70,3.26,2.78)],.012,steel)
for j in range(4):
    bar('Kaki lemari',(2.24+.71*(j%2),4.24+.35*(j//2),F),(2.24+.71*(j%2),4.24+.35*(j//2),.28),.035,walnut)
vessel(-1.56,10.46,1.116,.083,.145,ceramic)
for j in range(4):
    xx=-1.61+j*.029
    bar('Gagang sutil',(xx,10.46,1.20),(xx+.022*(j-1),10.44,1.45+j*.02),.009,walnut)
    soft('Sendok kayu',xx+.022*(j-1),10.44,1.454+j*.02,.042,.019,.074,oak)
# Rounded mirror bezel and an indirect sconce.
for r,y,mat in [(.478,10.614,walnut),(.455,10.596,mirror)]:
    disc_y('Cermin lingkaran',2.94,y,1.976,r,mat)
for j in [-1,1]:
    furniture('Dudukan lampu cermin',(2.94+.33*j,10.58,2.56),(.031,.15,.05),steel,.006)
bar('Lampu di atas cermin',(2.54,10.51,2.56),(3.34,10.51,2.56),.026,warm)
tube('Selang bidet',[(4.36,10.64,.84),(4.43,10.56,.51),(4.55,10.55,.47),(4.52,10.6,.90)],.009,steel)
bar('Semprotan bidet',(4.52,10.60,.85),(4.49,10.55,.965),.017,steel)
for i in range(5):
    soft('Cucian lipat',.99,10.32,1.228+i*.038,.37,.26,.046,[sheets,throw][i%2])
disc_y('Kaca dalam mesin',.019,9.987,.655,.151,base('Kaca gelap',(.038,.071,.078),.12,.47))
for j in range(4):
    disc_y('Tombol mesin',-.22+j*.047,9.988,.938,.012,steel)

# Cotton yarn relief and a low-frequency dye variation survive denoising in close-ups.
for material,light,dark in [
    (throw,(.25,.361,.278),(.131,.212,.160)),
    (sheets,(.86,.81,.715),(.64,.59,.51)),
    (cushion,(.350,.337,.206),(.209,.209,.128)),
    (linen,(.75,.619,.443),(.55,.437,.30)),
    (ink,(.092,.164,.198),(.046,.092,.124))]:
    tree=material.node_tree;n=tree.nodes;link=tree.links.new
    tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=125;noise.inputs['Detail'].default_value=2.7
    link(tc.outputs['Object'],noise.inputs['Vector'])
    dye=n.new('ShaderNodeValToRGB');dye.color_ramp.elements[0].color=(*dark,1);dye.color_ramp.elements[1].color=(*light,1)
    link(noise.outputs['Fac'],dye.inputs[0]);link(dye.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
    bs=n.get('Principled BSDF');bs.inputs['Sheen Weight'].default_value=.22
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0010;bump.inputs['Strength'].default_value=.32
    link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
# Seat welt follows the rounded cushion outline rather than the rectangular base.
for j in range(3):
    y=2.81+j*.87
    pts=[]
    for i in range(65):
        a=i*2*pi/64
        pts.append((-4.99+.357*math.copysign(abs(cos(a))**.46,cos(a)),y+.416*math.copysign(abs(sin(a))**.46,sin(a)),.798))
    tube('Bis dudukan',pts,.0045,throw)
for xx in [-3.39,-3.16]:
    for level in range(2):
        lathe('Piring rak dapur',xx,10.48,1.944+.016*level,[(.015,0),(.066,.002),(.085,.015),(.080,.019)],ceramic)
# The fixed shower return protects the WC. The opening faces the middle of the room.
mesh('Sekat mandi',[(4.66,10.66,F+.028),(4.66,9.89,F+.028),(4.66,9.89,2.17),(4.66,10.66,2.17)],[(0,1,2,3)],glass,150)
bar('Pinggir sekat',(4.66,9.89,F+.028),(4.66,9.89,2.17),.009,steel)
for z in [.40,1.85]:furniture('Klem sekat',(4.66,10.63,z),(.049,.082,.046),steel,.005)
for j in range(7):
    for k in range(8):
        furniture('Tegel antiselip',(4.73+j*.159,9.54+k*.149,.213),(.156,.146,.016),sand,.002)
# Place the drain flush with the finished shower floor.
sc.objects['Strip drain'].location.z+=.022
for o in list(sc.objects):
    if o.name.startswith('Lubang drain'):o.location.z+=.022
# Electrical faceplates carry modeled rocker switches and socket inserts.
for x,y,z,axis in [(-5.688,5.16,1.20,'y'),(5.51,4.696,.93,'x'),(3.61,8.099,1.24,'x'),(-4.47,10.65,1.46,'x')]:
    size=(.128,.018,.083) if axis=='x' else (.018,.128,.083)
    furniture('Pelat sakelar',(x,y,z),size,ceramic,.006)
    for sign in [-1,1]:
        pos=(x+.026*sign,y-.014,z) if axis=='x' else (x+.014,y+.026*sign,z)
        dim=(.038,.012,.052) if axis=='x' else (.012,.038,.052)
        furniture('Tuas sakelar',pos,dim,soffit,.003)

# End the long view in a planted screen; the laundry is reached around its right edge.
for j in range(12):
    x=-.83+j*.105
    box('Sirip penyaring ceruk',(x,9.06,.97),(.049,.094,1.55),oak,166+j*.25,bevel=.006)
for z in [.40,1.62]:box('Palang sirip',(-.25,9.101,z),(1.27,.048,.045),walnut,166)
# Polished river stones gather naturally around the tree wells in the open strip.
river=[base('Batu kali '+str(i),c,.70) for i,c in enumerate([(.22,.217,.19),(.34,.32,.27),(.16,.176,.15)])]
for j in range(70):
    center=4.14 if j<40 else 8.12
    a=rng.uniform(-pi,pi);r=rng.uniform(.18,.64);x=-.07+r*cos(a);y=center+r*sin(a)
    rr=rng.uniform(.035,.092)
    ob=soft('Batu taman',x,y,.117+rr*.19,rr*1.9,rr*1.37,rr*.64,river[j%3])
    ob.rotation_euler.z=a
    items[-1]=(ob,174+j*.04,301)

# Luminaires are fixed to the canopy bays; the pool of light follows each fixture.
for x,y,z in [(3.0,-2.38,2.71),(4.94,.42,2.71),(-4.96,.59,2.87),(-1.48,.39,2.87)]:
    bar('Trim de plafon',(x,y,z-.014),(x,y,z+.012),.062,charcoal)
    bar('Diffuser de plafon',(x,y,z-.019),(x,y,z-.014),.044,warm)
    area('Sconce kanopi',(x,y,z-.033),(x+.04,y+.18,F),46,(1,.67,.39),.22,165)
# Bicycle drivetrain and the kickstand supporting the parked frame.
for radius,x,yy,zz in [(.085,5.585,-.62,.49),(.035,5.575,-.98,.47)]:
    pts=[(x,yy+radius*cos(i*pi/18),zz+radius*sin(i*pi/18)) for i in range(37)]
    tube('Gir rantai sepeda',pts,.007,steel)
tube('Rantai sepeda',[(5.58,-.995,.50),(5.58,-.61,.57),(5.58,-.55,.51),(5.58,-.62,.408),(5.58,-1.00,.435),(5.58,-1.015,.47),(5.58,-.995,.50)],.004,charcoal)
for side in [-1,1]:
    xx=5.54+side*.050;yy=-.62+side*.096;zz=.49+side*.042
    bar('Engkol sepeda',(xx,-.62,.49),(xx,yy,zz),.012,steel)
    furniture('Pedal',(xx+side*.046,yy,zz),(.104,.072,.019),black,.004)
bar('Standar sepeda',(5.54,-.71,.465),(5.40,-.79,.135),.009,charcoal)
exec(compile((ROOT/'film.py').read_text(),str(ROOT/'film.py'),'exec'))
