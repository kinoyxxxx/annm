"""Vertical architectural construction time-lapse. Units are metres."""
from pathlib import Path
import bpy, sys, random, math, time, json
from mathutils import Vector
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
rng=random.Random(2081)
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
road=scan('Aspal diguyur hujan','asphalt_02',4.30,bump=.80,wet=True)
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

# A sloping drainage edge follows the lane. Small concrete bridges leave the channel exposed.
box('Gang aspal', (0,-8.45,-.14),(85,15,.25),road)
box('Dasar selokan',(0,-.70,-.24),(80,.65,.22),concrete)
water=base('Air selokan',(.035,.047,.038),.075,.26)
box('Aliran air',(0,-.75,-.112),(80,.52,.016),water)
box('Bibir jalan',(0,-1.02,-.025),(80,.14,.14),concrete)
box('Lahan kavling',(0,3.4,-.10),(6.4,7.85,.28),dirt)
for x in [-2.65,-.85,1.05,2.77]:
    rod('Patok ukur',(x,-.42,.02),(x+.012,-.42,.45),.023,wood,1,34)
wire('Benang ukur',[(-2.65,-.42,.33),(0,-.42,.31),(2.77,-.42,.34)],.004,linen,1,34)
for i in range(3):
    for j in range(8-i*2):
        box('Stok batako',(-2.62+j*.33,-.32+(j%2)*.16,.10+i*.19),(.31,.15,.175),concrete,1,112,.005)
for i in range(6):
    rod('Besi siap cor',(2.42+i*.038,.03,.10),(2.48+i*.038,3.8,.105),.014,rust,1,102)
# Main house, facade on y=0. A privacy wall encloses either side of the narrow lot.
for i,x in enumerate([-2.59,0,2.59]):
    for j,y in enumerate([.20,3.1,6.14]):
        t=23+i*2+j*2
        box('Poer setempat',(x,y,.18),(.77,.75,.45),concrete,t)
        box('Kolom dasar',(x,y,.49),(.29,.29,.83),concrete,t+8)
        for dx in [-.07,.07]:
            rod('Tulangan kolom',(x+dx,y-.07,.33),(x+dx,y-.07,4.01),.013,rust,t+5,93)
for x in (-2.62,2.62):
    box('Sloof memanjang',(x,3.23,.53),(.23,6.4,.39),concrete,39)
for j in range(4):
    box('Sloof melintang',(0,.14+j*2.04,.53),(5.45,.23,.39),concrete,40+j)
box('Pondasi teras',(0,2.73,.36),(5.64,7.18,.68),concrete,48)
box('Teras dan lantai',(0,2.73,.735),(5.72,7.23,.15),stone,51,bevel=.012)
for i in range(4):
    box('Anak tangga',(1.88,-1.625+i*.25,.093*(i+1)),(1.55,.27,.186*(i+1)),stone,50+i*2,bevel=.012)
for i,x in enumerate([-2.60,.03,2.60]):
    for j,y in enumerate([.18,3.2,6.13]):
        for floor,z in enumerate([.80,3.77]):
            h=2.84 if floor==0 else (2.72+.16*x)
            t=54+floor*24+i*2+j
            box('Kolom beton',(x,y,z+h/2),(.23,.26,h),concrete,t)
for z,st in [(3.57,71),(6.39,98)]:
    for x in [-2.59,2.59]:
        h=z if st==71 else z+x*.16
        box('Balok sisi',(x,3.15,h),(.26,6.2,.30),concrete,st)
# Four structural strips enclose the stairwell, including through the finished surfaces.
void_x=(-2.45,-.62)
void_y=(3.48,5.825)
def surround(name,x0,x1,y0,y1,z,h,mat,st,slope=0):
    for a,b,c,d in [(x0,void_x[0],y0,y1),(void_x[1],x1,y0,y1),
                    (*void_x,y0,void_y[0]),(*void_x,void_y[1],y1)]:
        x=(a+b)*.5
        part=box(name,(x,(c+d)*.5,z+slope*x),((b-a)*math.hypot(1,slope),d-c,h),mat,st)
        part.rotation_euler.y=-math.atan(slope)
surround('Pelat lantai atas',-2.79,2.79,-.345,6.405,3.71,.21,concrete,76)
def wall(name,x,y,z,w,d,h,t,mat=plaster):
    # Actual courses of blockwork appear before the final plaster pass.
    courses=max(1,round(h/.43));finish=150+int(abs(x)*1.8)
    for i in range(courses):
        zh=h/courses;box('Bata '+name,(x,y,z+zh*(i+.5)),(w,d,zh-.006),brick,min(t+i,finish-1),finish+2.5)
    return box(name,(x,y,z+h/2),(w+.014,d+.014,h),mat,finish,bevel=.008)
for k,z in enumerate([.80,3.81]):
    t=88+16*k
    for x in [-2.7,2.7]:
        h=2.8 if k==0 else 2.72+.16*x
        wall('Dinding privasi',x,3.12,z,.18,6.5,h,t)
    wall('Belakang',0,6.27,z,5.4,.2,2.80,t)
# Upper sill and deep white box frame, lower west living window and recessed entrance.
wall('Ambang atas',0,-.03,3.80,5.56,.27,.66,107)
wall('Pipi barat',-2.56,.00,4.46,.39,.30,1.72,110)
wall('Pipi timur',2.54,.00,4.46,.45,.30,2.48,110)
wall('Dada lantai dasar',-1.08,.09,.80,3.27,.23,.68,92)
wall('Pipi bawah',-2.53,.09,1.48,.41,.23,2.08,93)
wall('Kolom pintu',.72,.12,.80,.33,.24,2.77,98)
wall('Dinding kanan pintu',2.33,.29,.80,.83,.29,2.8,100)
wall('Lintel bawah',-1.03,.09,3.16,3.43,.24,.40,100)
wall('Lintel pintu',1.39,.29,3.07,1.03,.29,.49,101)
# Wedge under a single-pitch roof, panels have level heads as in a real storefront.
def wedge(name,y,depth,bottom,start):
    xa,xb=-2.80,2.80
    vs=[(x,yy,z) for yy in [y-depth/2,y+depth/2] for x,z in [(xa,bottom),(xb,bottom),(xb,6.88+.16*xb),(xa,6.88+.16*xa)]]
    return mesh(name,vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],plaster,start)
# Close the wall heads before the roof is laid. Render finish replaces rough brick.
for yy in [-.03,6.26]:
    form=wedge('Tutup pasangan',yy,.26,6.10,122);form.data.materials[0]=brick
    items[-1]=(form,122,151)
    wedge('Tympanon',yy,.27,6.10,151)
for xx in [-2.70,2.70]:
    z0=3.81+2.72+.16*xx;z1=6.94+.16*xx
    box('Kepala tembok samping',(xx,3.10,(z0+z1)/2),(.19,6.52,z1-z0),brick,122,151)
    box('Plester kepala samping',(xx,3.10,(z0+z1)/2),(.195,6.52,z1-z0),plaster,151)
surround('Plafon ruang atas',-2.685,2.685,-.11,6.07,6.30,.09,soffit,156)
def window(x1,x2,y,z1,z2,n,st):
    h=z2-z1;w=(x2-x1)/n
    for k in range(n):
        t=st+k*2;x=x1+w*(k+.5)
        mesh('Kaca jendela',[(x-w/2+.027,y,z1+.032),(x+w/2-.027,y,z1+.032),(x+w/2-.027,y,z2-.032),(x-w/2+.027,y,z2-.032)],[(0,1,2,3)],glass,t+2)
        for edge in [z1,z2]:
            box('Rel horizontal',(x,y-.012,edge),(w,.088,.050),al,t,bevel=.004)
        for xx in [x-w*.5+.019,x+w*.5-.019]:
            box('Kusen aluminium',(xx,y-.009,(z1+z2)/2),(.038,.08,h),al,t,bevel=.003)
        if k%2==0:
            box('Handle kait',(x+w*.37,y-.065,z1+h*.46),(.019,.027,.105),iron,t+2)
window(-2.35,.57,.095,1.46,3.16,3,159)
window(-2.38,2.33,-.025,4.45,6.12,5,158)
before_door=set(sc.objects)
window(.89,1.94,.33,.81,3.09,1,165)
box('Tarikan pintu',(1.76,.245,1.86),(.031,.043,.36),iron,169,bevel=.01)
box('Bibir teritis lantai',(0,-.13,3.66),(5.67,.78,.25),plaster,151,bevel=.012)
door_parts=[(o,o.location.copy()) for o in sc.objects if o not in before_door and (o.name.startswith(('Kaca jendela','Rel horizontal','Kusen aluminium','Handle kait','Tarikan pintu')))]
# Slatted bay returns on the east side, with slim battens behind them.
def lattice(x1,x2,y,z1,z2,ret,st):
    for i in range(round((x2-x1)/.105)+1):
        box('Bilahan jati vertikal',(x1+i*.105+.003*sin(4.8*i),y+.002*cos(1.2*i),(z1+z2)/2),(.044+.003*cos(i),.082,z2-z1),wood,st+i//2,bevel=.004)
    for i in range(1,int(ret/.105)+1):
        box('Bilahan balik',(x2,y+i*.105,(z1+z2)/2),(.066,.043,z2-z1),wood,st+6+i//2,bevel=.003)
    for z in [z1+.022,(z1+z2)/2,z2-.022]:
        box('Rangka kisi',(0.5*(x1+x2),y+.045,z),(x2-x1+.078,.048,.046),wood,st)
        box('Rangka balik',(x2,y+ret/2,z),(.046,ret,.046),wood,st)
lattice(.58,2.42,-.52,3.87,6.27,.54,176)
lattice(-.30,.56,-.29,1.48,3.17,.38,182)
# Tile roof with a real lapped pantile profile. Each installed strip is a single mesh.
def pantiles(cx,yfront,half,depth,elev,slope,st,main):
    # Corrugations follow drainage down the mono pitch across X.
    ang=-math.atan(slope);run=2*half;front_z=elev
    if main:
        surround('Lis dan plafon miring',-half,half,yfront,yfront+depth,elev,.145,soffit,st,slope)
    else:
        deck=box('Papan lis',(cx,yfront+depth/2,elev),(run*math.hypot(1,slope),depth,.145),wood,st)
        deck.rotation_euler.y=ang
    for j in range(math.ceil(depth/.235)):
        yc=yfront+j*.235
        vs=[];fs=[];nr=math.ceil(run/.37);nc=8
        for i in range(nr):
            xa=-half+i*run/nr;xb=xa+run/nr+.027
            if main and yc+.235>void_y[0]-.035 and yc<void_y[1]+.035 and cx+xb>void_x[0]-.035 and cx+xa<void_x[1]+.035:
                continue
            idx=len(vs)
            for x in (xa,xa+.033,xb):
                for k in range(nc+1):
                    yy=.235*k/nc; profile=.052*(.5+.5*cos(2*pi*k/nc))**1.25
                    lip=.016*(xb-x)/(xb-xa)
                    vs.append((cx+x,yc+yy,elev+slope*x+.083+profile+lip))
            for row in range(2):
                for k in range(nc):
                    a=idx+row*(nc+1)+k;fs.append((a,a+nc+1,a+nc+2,a+1))
        mesh('Baris genteng',vs,fs,tile,st+(j//3 if main else 0))
pantiles(0,-.99,3.02,7.78,6.99,.16,157,True)
# Interior volumes, fabric, lighting fixtures and modest domestic objects.
for z,st in [(.82,151)]:
    box('Finis lantai',(0,3.12,z),(5.27,6.22,.045),wood,st)
    box('Dinding dalam',(.60,4.4,z+1.39),(.16,3.25,2.78),soffit,st)
    box('Bangku sofa',(-1.45,1.96,z+.32),(1.74,.73,.41),cushion,st+2,bevel=.09)
    box('Sandaran',(-1.46,2.24,z+.59),(1.75,.24,.68),cushion,st+2,bevel=.09)
    for k in range(2):
        box('Bantal',(-1.86+.83*k,1.92,z+.53),(.79,.51,.12),linen,st+2,bevel=.05)
    for k in range(3):
        box('Pintu kabinet',(.97+k*.55,2.81,z+.46),(.53,.50,.9),wood,st+1,bevel=.01)
    box('Top dapur',(1.55,2.80,z+.94),(1.8,.58,.06),soffit,st+1)
    for i in range(1 if z<2 else 2):
        x=-1.52+.86*i;wire('Kabel fitting',[(x,1.36,z+2.58),(x,1.36,z+2.07+.12*i)],.009,black,st+2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=(x,1.36,z+1.98+.12*i))
        ob=bpy.context.object;ob.scale=(.095,.095,.078);ob.data.materials.append(warm);items.append((ob,st+2,301))
        lamp('Bohlam opal',(x,1.36,z+1.92+.12*i),28,(1,.59,.30),.12,st+2)
    area('Lampu ruang',(-.85,2.45,z+2.45),(-1,1.70,z+.30),98,(1,.54,.27),1.15,st+2)
    area('Lampu dapur',(1.9,2.44,z+2.30),(1.35,2.9,z+.65),75,(1,.60,.32),.72,st+2)
for x,z in [(2.22,2.83),(-2.55,3.01)]:
    box('Kap lampu dinding',(x,-.005,z),(.14,.15,.23),iron,174,bevel=.018)
    box('Difuser bawah',(x,-.006,z-.119),(.11,.12,.012),warm,174)
    area('Wall wash',(x,-.13,z-.12),(x,.08,z-.95),36,(1,.61,.29),.15,174)
# Neighboring plots follow irregular setbacks with individual doors, vents, rain pipes and fences.
neighbor_mats=[oldpaint,dirty,scan('Kapur pudar','plastered_wall_04',3.5,(.56,.47,.36),.68),scan('Plester dapur lama','worn_cracked_plaster',3.7,(.53,.53,.40),.55),brick,scan('Biru abu','concrete_wall_005',4.8,(.31,.40,.43),.70)]
def roof_fill(x,w,y,d,h,elev,pitch,mat):
    # Model the sloping wall head up to the underside of the roof.
    vs=[(x+xx,yy,zz) for yy in [y,y+d] for xx,zz in
        [(-w/2,h-.56),(w/2,h-.56),(w/2,elev+pitch*w/2-.045),(-w/2,elev-pitch*w/2-.045)]]
    mesh('Pasangan di bawah atap',vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat)
def neighbor(x,w,y,h,idx):
    m=neighbor_mats[idx%len(neighbor_mats)]
    roof_fill(x,w,y,5.1,h,h+.13,.10*(-1 if idx%2 else 1),m)
    box('Rumah kampung',(x,y+2.55,(h-.56)/2),(w,5.1,h-.56),m)
    box('Plint lembap',(x,y-.025,.24),(w+.025,.07,.48),concrete)
    box('Batu tepi',(x,y-.30,.115),(w+.04,.63,.23),stone,bevel=.016)
    for k in range(2 if h>4.6 else 1):
        z=.24+k*2.55
        for j in range(2):
            xx=x-w*.24+j*w*.48
            ww=min(1.27,w*.33); hh=1.60 if j==0 else 1.14;zc=z+(1.10 if j==0 else 1.40)
            box('Bingkai kusam',(xx,y-.043,zc),(ww+.13,.14,hh+.12),wood,bevel=.012)
            box('Kedalaman bukaan',(xx,y-.119,zc),(ww,.035,hh),black)
            for q in range(2):
                xpos=xx-ww*.25+q*ww*.50
                if j==0 or idx%3:
                    for s in range(10):
                        ob=box('Jalusi kayu',(xpos,y-.163,zc-hh*.46+s*hh*.097),(ww*.42,.072,hh*.075),wood);ob.rotation_euler.x=-.23
                else:
                    box('Pantulan tetangga',(xpos,y-.14,zc),(ww*.44,.015,hh*.91),al)
            box('Ambang menetes',(xx,y-.13,zc-hh*.50-.068),(ww+.25,.24,.079),concrete)
        for j in range(7):
            box('Lubang angin',(x-w*.28+j*.117,y-.052,z+2.22),(.078,.017,.116),black)
    pantiles(x,y-.39,w/2+.17,5.83,h+.13,.10*(-1 if idx%2 else 1),1,False)
    if h>4.6:
        aw=box('Kanopi seng',(x,y-.34,2.65),(w-.13,1.02,.085),iron);aw.rotation_euler.x=.15
    rod('Pipa air hujan',(x+w*.45,y-.14,.20),(x+w*.45,y-.14,h-.16),.046,concrete)
    for j in range(2):
        box('Kotak meter',(x+w*.39,y-.122,1.39+j*.27),(.21,.11,.24),iron,bevel=.016)
    box('Bekas ambang',(x,y-.53,.26),(w*.48,.17,.13),concrete)
    for j in range(int(w/.19)//2):
        xx=x-w*.49+j*.19
        rod('Jeruji',(xx,y-.54,.30),(xx,y-.54,1.04+.055*(j%2)),.014,iron)
    box('Rel pagar',(x-w*.26,y-.54,.91),(w*.46,.037,.033),iron)
    if idx%3:
        box('Lampu teras lama',(x+.38,y-.11,2.30),(.11,.11,.17),warm)
        lamp('Pijar gang',(x+.38,y-.32,2.28),19,(1,.54,.26),.12)
for idx,(x,w,y,h) in enumerate([(-5.13,4.38,.48,4.62),(5.05,4.28,.68,3.65),(-9.55,4.2,.65,5.45),(9.62,4.70,.15,5.10),(-14.0,4.54,-.25,3.43),(-18.54,4.2,.18,5.38),(-23.05,4.6,.03,4.11),(-28.1,5.0,.41,4.6)]):
    neighbor(x,w,y,h,idx)
# Enclose the rear property line. Neighbors remain visible across the empty lot.
box('Tanah permukiman',(0,14,-.24),(75,26,.29),dirt)
box('Tembok batas belakang',(0,7.04,1.10),(7.1,.22,2.22),dirty)
box('Koping tembok',(0,7.04,2.22),(7.18,.27,.085),concrete)
for x in [-2.98,-1.1,1.0,2.99]:
    box('Pilar batas',(x,7.0,1.16),(.19,.32,2.31),concrete)
for j,(x,y,h) in enumerate([(-4.52,9.7,6.35),(.05,10.1,5.12),(4.60,9.36,6.14)]):
    neighbor(x,4.42,y,h,j+3)
rod('Tandon air',(-1.06,12.07,4.25),(-1.06,12.07,5.27),.44,oldpaint)
for z in [4.36,4.55,5.02,5.19]:
    rod('Cincin tandon',(-1.06,12.07,z),(-1.06,12.07,z+.035),.454,oldpaint)
rod('Pipa toren',(-1.47,12.07,3.45),(-1.47,12.07,4.55),.031,porcelain)
rod('Tiang antena',(1.48,11.1,4.24),(1.46,11.1,6.31),.016,al)
rod('Boom antena',(1.08,11.1,6.19),(1.93,11.1,6.19),.012,al)
for j in range(7):
    x=1.1+j*.13;l=.26-j*.021
    rod('Elemen antena',(x,11.1-l,6.19),(x,11.1+l,6.19),.007,al)
# Slumped earth and coarse aggregate interrupt the flat plot surface before the pour.
for j in range(29):
    x=rng.uniform(-2.55,2.56);y=rng.uniform(.20,5.75)
    radius=rng.uniform(.16,.57);h=rng.uniform(.07,.23);vs=[(x,y,.037+h)]
    for k in range(10):
        a=k*2*pi/10;r=radius*rng.uniform(.70,1.2)
        vs.append((x+r*cos(a),y+r*sin(a)*.76,.023+rng.uniform(-.009,.004)))
    mesh('Urugan kasar',vs,[(0,k+1,(k+1)%10+1) for k in range(10)],dirt,1,48)
for j in range(4):
    xx=-2.68+j*1.77
    box('Galian dangkal',(xx,3.06,.041),(.18,6.25,.015),concrete,21+j,48)

# Return of another row where the lane recedes behind the left-hand houses.
for j in range(6):
    x=-9.8-j*4.45;box('Sebrang gang',(x,-6.68,1.95+(j%2)*.4),(4.22,3.0,3.90+(j%2)*.8),oldpaint if j%2 else dirty)
    pantiles(x,-8.35,2.27,3.5,4.02+(j%2)*.8,-.13,1,False)
for x in [-19.5,-6.5,7.9,21.0]:
    y=-3.02;rod('Tiang beton',(x,y,0),(x+.07,y,7.51),.103,concrete)
    box('Palang kabel',(x,y,7.01),(.18,1.1,.09),iron)
    for j in range(3):
        rod('Isolator porselen',(x,y-.40+j*.4,7.04),(x,y-.40+j*.4,7.22),.050,porcelain)
for i,(xa,xb) in enumerate([(-34,-19.5),(-19.5,-6.5),(-6.5,7.9),(7.9,21)]):
    if xa==-6.5:continue  # The utilities terminate at the two side poles.
    for j in range(4):
        y=-3.44+j*.30;z=7.18 if j<3 else 6.42
        sag=.38+.10*j
        wire('Kabel udara',[(xa,y,z),((xa+xb)/2,y+.11,z-sag),(xb,y,z+.015)],.009 if j<3 else .015,black)
for px,x,z in [(-19.5,-14.0,3.64),(-6.5,-4.0,4.02),(7.9,5.4,3.54)]:
    wire('Kabel sambungan',[(px,-2.54,6.42),((px+x)/2,-.83,z+.19),(x,.41,z)],.012,black)

# Utilities on the exposed side of the existing house, with hardware and water stains.
x=-2.91;y=1.91;z=3.40
box('AC tetangga',(x,y,z),(.36,.74,.46),soffit,bevel=.024)
rod('Kipas luar',(x+.18,y+.09,z),(x+.197,y+.09,z),.158,iron)
for j in range(10):
    box('Kisi kondensor',(x+.21,y-.18,z-.174+j*.037),(.018,.26,.014),al)
for j in range(7):
    ob=box('Tralis kipas',(x+.208,y+.09,z),(.012,.307,.014),concrete);ob.rotation_euler.x=pi*j/7
for yy in [y-.24,y+.24]:
    box('Konsol siku',(x,yy,z-.27),(.45,.04,.035),iron)
wire('Selang pembuangan',[(x+.06,y+.38,z-.14),(x+.11,y+.52,z-.40),(x+.11,y+.51,.52),(x+.11,y+.69,.36)],.014,porcelain)
for j in range(5):
    box('Roster samping',(-2.922,3.41+j*.20,3.78),(.028,.145,.118),iron)
for i in range(85):
    xx=rng.uniform(-2.61,2.65);yy=rng.uniform(.15,5.8);r=rng.uniform(.025,.105)
    vs=[(xx-r,yy-.38*r,.049),(xx-.17*r,yy-r,.049),(xx+r,yy-.31*r,.049),(xx+.71*r,yy+.70*r,.049),(xx-.55*r,yy+.61*r,.049),(xx,yy,.05+r*.62)]
    mesh('Pecahan batu kavling',vs,[(k,(k+1)%5,5) for k in range(5)],gravel if i%4 else concrete,1,48)
for xx in [-2.89,-1.12,.59,2.72]:
    for zz in [1.65,3.10,4.51]:
        for ii in range(3):
            wire('Ikat perancah',[(xx-.033,-.69,zz-.025+ii*.014),(xx+.025,-.704,zz+.007+ii*.014),(xx+.042,-.655,zz+.021+ii*.014)],.0058,black,79,157)

# Both exposed footings and active structure carry temporary bamboo scaffolds.
for x in [-2.89,-1.12,.59,2.72]:
    for y in [-.65,-.34]:
        rod('Perancah bambu',(x,y,.12),(x+.028,y,5.47),.031,wood,76,157)
    for z in [1.63,3.08,4.49]:
        rod('Gelagar perancah',(x,-.70,z),(x,-.19,z),.031,wood,77,157)
for z in [1.65,3.10,4.51]:
    box('Papan perancah',(-.06,-.49,z),(5.86,.30,.052),wood,78,157)
for j in range(3):
    rod('Pengaku bambu',(-2.89+j*1.83,-.67,.34),(-1.12+j*1.83,-.67,3.10),.023,wood,79,157)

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
for left,right in [(-2.73,.91),(2.69,2.78)]:
    if right-left<.2:continue
    box('Bedeng',(0.5*(left+right),-.56,.87),(right-left,.51,.18),stone,192,bevel=.012)
    box('Media tanam',(0.5*(left+right),-.56,.967),(right-left-.07,.43,.03),gravel,193)
for j,(name,x,h) in enumerate([('tree_small_02',-2.32,1.48),('fern_02',-1.62,.48),('shrub_04',-.91,.67),('fern_02',-.47,.44),('fern_02',.14,.37),('potted_plant_04',2.51,.95),('potted_plant_02',.70,.71)]):
    plant(name,(x,-.50,.986 if x<.50 else .811),h,197+j*2)
for i,x in enumerate([-7,-6.2,-3.6,-3.2,3.52,4.26,6.65,-10.31]):
    plant(['potted_plant_02','fern_02','potted_plant_04'][i%3],(x,-.03,.23),rng.uniform(.38,.95),1)
plant('tree_small_02',(-4.16,.02,.19),2.02,1)
plant('shrub_04',(3.45,.05,.23),1.26,1)
for i in range(90):
    x=rng.uniform(-15,8);y=rng.uniform(-2.75,-1.13) if i%3 else rng.uniform(-5.5,-1.15)
    length=rng.uniform(.028,.096);w=length*rng.uniform(.22,.39)
    vs=[(-length*.5,0,.001),(0,-w,.003),(length*.5,0,.01),(0,w,.005),(0,0,.014)]
    ob=mesh('Daun gugur',vs,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],wood if i%3 else rust);ob.location=(x,y,-.009);ob.rotation_euler.z=rng.uniform(-pi,pi)
for x in [-2.36,-.58,2.49]:
    lamp('Aksen kebun',(x,-.64,1.04),11,(1,.65,.32),.085,203)

bookcols=[base('Sampul bata',(.29,.106,.065)),base('Sampul sage',(.16,.24,.19)),base('Sampul kertas',(.57,.48,.36))]
for k in range(3):
    box('Papan kabinet atas',(1.01+k*.52,2.79,2.40),(.49,.38,.55),soffit,163,bevel=.011)
    box('Pegangan kabinet',(1.10+k*.52,2.588,2.22),(.13,.022,.012),iron,163)
box('Dinding ruang keluarga',(-1.54,3.12,2.24),(2.10,.105,2.78),soffit,156)
for k in range(2):
    xx=-2.04+.52*k;zz=2.55+.06*k
    box('Bingkai cetak seni',(xx,3.042,zz),(.41,.046,.57),wood,157)
    box('Passepartout',(xx,3.014,zz),(.36,.012,.51),linen,157)
    box('Cetak abstrak',(xx+.018,3.005,zz-.01),(.20,.008,.31),bookcols[k],157)
box('Meja rendah',(-1.46,.92,1.22),(.92,.49,.065),wood,162,bevel=.026)
for x in [-1.79,-1.14]:
    rod('Kaki meja',(x,.93,.84),(x,.93,1.20),.027,iron,162)
for k in range(3):
    ob=box('Buku meja',(-1.38,.89,1.268+.037*k),(.29,.21,.033),bookcols[k],163);ob.rotation_euler.z=.10*k
for xx,w,z,h,y in [(-2.31,.34,1.53,1.57,.36),(-2.33,.47,4.47,1.63,.28),(1.79,.39,4.47,1.64,.29)]:
    vs=[];fs=[];count=42
    for j in range(4):
        for i in range(count+1):
            u=i/count;v=j/3
            vs.append((xx+u*w*(1.10-.10*v),y+.046*sin(u*8*pi+.19*v),z+v*h+.013*cos(u*8*pi)*(1-v)))
    for j in range(3):
        for i in range(count):
            a=j*(count+1)+i;fs.append((a,a+1,a+count+2,a+count+1))
    mesh('Tirai linen lipit',vs,fs,linen,166)
for x1,x2,y,z in [(-2.34,.57,.075,1.44),(-2.40,2.36,-.025,4.43)]:
    box('Tetes ambang batu',((x1+x2)/2,y-.07,z),(x2-x1+.06,.24,.055),stone,156,bevel=.008)
rod('Talang sisi rendah',(-3.03,-.99,6.50),(-3.03,6.72,6.50),.061,iron,148)
wire('Pipa buangan',[(-3.03,-.57,6.49),(-3.04,-.52,6.30),(-2.83,.02,6.09),(-2.83,.02,.38),(-2.83,-.23,.20)],.044,iron,156)
for j in range(4):
    box('Bibir tangga',(1.88+.005*sin(j),-1.757+j*.25+.003*cos(j),.186*(j+1)-.014),(1.57-.009*sin(j),.048+.003*cos(j),.035),concrete,56+j,bevel=.006)
for j in range(4):
    x0=-5+j*2.33;y0=-2.16-.72*(j%2)
    wire('Retak aspal',[(x0+k*.16,y0+.085*sin(1.7*k+j)+k*.029,-.012) for k in range(9)],.0038,black)
for j in range(3):
    x=-2.44+j*.21
    box('Kisi saluran',(x,-.87,-.015),(.072,.57,.038),iron)

# HDRI provides real luminance distribution and wet-road / glass reflections.
world=bpy.data.worlds.new('Langit sesudah hujan');sc.world=world;world.use_nodes=True
nt=world.node_tree;env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(ASSETS/'dusk.hdr'))
tex=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeMapping');mapping.inputs['Rotation'].default_value[2]=2.05;nt.links.new(tex.outputs['Generated'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],env.inputs[0])
bg=nt.nodes.get('Background');nt.links.new(env.outputs[0],bg.inputs[0])
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3;sc.cycles.transparent_max_bounces=6;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.fps=30
sc.view_settings.view_transform='AgX'
camdata=bpy.data.cameras.new('Kamera gang');camera=add('Kamera',camdata);sc.camera=camera
camdata.sensor_fit='VERTICAL';camdata.sensor_height=32;camdata.lens=27.3
# Continue the approved base scene with the interior, neighborhood and shot timing.
exec(compile((ROOT/'film.py').read_text(),str(ROOT/'film.py'),'exec'))
