"""Additional geometry and camera movement for the 75-second film."""
camdata.dof.use_dof=False
camdata.clip_start=.025
sc.render.use_motion_blur=False
sc.frame_end=2250
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
sc.cycles.filter_width=1.20
# A camera-ray sky keeps the reflected light from the dusk panorama.
sky_bg=nt.nodes.new('ShaderNodeBackground')
sky_coord=tex.outputs['Generated']
sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(sky_coord,sep.inputs[0])
ramp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(sep.outputs['Z'],ramp.inputs[0])
ramp.color_ramp.elements[0].color=(.88,.58,.41,1)
ramp.color_ramp.elements[1].color=(.115,.23,.43,1)
el=ramp.color_ramp.elements.new(.26);el.color=(.47,.53,.62,1)
cloud=nt.nodes.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=9
cloud.inputs['Detail'].default_value=5;cloud.inputs['Roughness'].default_value=.62
sky_map=nt.nodes.new('ShaderNodeVectorMath');sky_map.operation='MULTIPLY'
nt.links.new(sky_coord,sky_map.inputs[0]);sky_map.inputs[1].default_value=(1,1,3.8)
nt.links.new(sky_map.outputs[0],cloud.inputs[0])
blend=nt.nodes.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.43
nt.links.new(ramp.outputs[0],blend.inputs[1]);nt.links.new(cloud.outputs[0],blend.inputs[2])
nt.links.new(blend.outputs[0],sky_bg.inputs[0])
path=nt.nodes.new('ShaderNodeLightPath');sky_mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(path.outputs['Is Camera Ray'],sky_mix.inputs[0]);nt.links.new(bg.outputs[0],sky_mix.inputs[1])
nt.links.new(sky_bg.outputs[0],sky_mix.inputs[2]);nt.links.new(sky_mix.outputs[0],nt.nodes.get('World Output').inputs[0])

# Real overlapping rooflines extend the settlement behind the facade.
for row in range(3):
    for col in range(13):
        x=(col-6)*4.85+rng.uniform(-.40,.40)
        y=17+row*6.5+rng.uniform(-.75,.75)
        w=rng.uniform(4.05,4.8);depth=rng.uniform(4.35,5.8);h=rng.uniform(3.2,7.)
        m=neighbor_mats[(col+2*row)%len(neighbor_mats)]
        box('Rumah belakang',(x,y+depth/2,(h-.56)/2),(w,depth,h-.56),m)
        pitch=rng.uniform(.13,.29)*(-1 if col%2 else 1)
        roof_fill(x,w,y,depth,h,h+.10,pitch,m)
        roof=box('Genteng kampung',(x,y+depth/2,h+.1),(w+.45,depth+.62,.14),tile)
        roof.rotation_euler.y=-math.atan(pitch)
        for q in (-1,1):
            xx=x+w*.24*q
            box('Lis kusen jauh',(xx,y-.045,h-1.06),(.94,.085,1.04),wood)
            box('Jendela jauh',(xx,y-.094,h-1.06),(.79,.026,.88),oldpaint if q<0 else black)
            box('Mesin kusen jauh',(xx,y-.115,h-1.06),(.04,.04,.88),wood)
        if (col+row)%3==0:
            rod('Toren belakang',(x+.4,y+2,h+.1),(x+.4,y+2,h+.90),.36,oldpaint)
            plant('tree_small_02',(x-w*.5,y+.1,0),h*.85,1)
box('Tanah kota',(0,33,-.31),(120,62,.45),dirt)
for px,py,h in [(-3.3,7.8,3.8),(6.9,7.6,4.0),(-7.0,10.1,5.4),(2.7,15.5,5.2),(10.6,.18,2.4)]:
    plant('tree_small_02',(px,py,.07),h,1)
for i in range(9):
    plant(['fern_02','shrub_02','fern_02'][i%3],(-2.57+i*.35,-.59+.075*sin(i*3),.986),.23+.1*(i%3),195+i)
# Low garden fence retains a view into the narrow terrace.
for j,x in enumerate([-2.76,.78]):
    box('Tiang pagar teras',(x,-.825,1.26),(.09,.09,.91),iron,196+j,bevel=.007)
for z in [1.03,1.56]:
    box('Palang pagar',(-.99,-.825,z),(3.55,.04,.045),iron,199)
for j in range(24):
    box('Batang pagar',(-2.69+j*.147,-.825,1.3),(.016,.027,.52),iron,199+j//4)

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
flooring('Ubin ruang keluarga',-2.59,2.59,.02,6.16,.854,.60,cream,155)
surround('Lantai kamar',-2.64,2.64,.01,6.2,3.84,.05,wood,155)

# Tall backsplash, cookware, an inset stainless sink and a swept faucet.
box('Dinding dapur',(1.60,3.13,2.24),(2.11,.12,2.78),plaster,156)
for j in range(3):
    for i in range(9):
        box('Keramik backsplash',(.67+.217*i,3.061,1.84+.124*j),(.214,.019,.120),teal,162,bevel=.003)
for xx in [.9,1.45,2.0]:
    box('Handle laci',(xx,2.546,1.54),(.19,.019,.018),iron,164)
box('Hob dua tungku',(1.00,2.78,1.816),(.59,.42,.019),black,163,bevel=.009)
for x in [.84,1.15]:
    bowl('Cincin kompor',x,2.78,1.827,[(.11,0),(.115,.014),(.087,.022),(.081,.006)],iron)
bowl('Panci enamel',.85,2.78,1.84,[(.001,0),(.092,0),(.108,.105),(.106,.12),(.099,.12),(.092,.02),(.001,.015)],oldpaint)
rod('Gagang panci',(.94,2.78,1.93),(1.17,2.77,1.95),.014,wood,165)
# Sink deck has an actual aperture.
for ob in sc.objects:
    if ob.name.startswith('Top dapur'):ob.hide_render=True;items[:]=[(o,a,b) for o,a,b in items if o!=ob]
for x,y,w,d in [(1.24,2.8,1.18,.58),(2.36,2.8,.18,.58),(2.05,3.04,.44,.10),(2.05,2.56,.44,.10)]:
    box('Meja kerja dapur',(x,y,1.76),(w,d,.065),soffit,160,bevel=.006)
bowl('Bak cuci',2.05,2.8,1.788,[(.05,-.15),(.19,-.10),(.23,0),(.22,.008),(.20,-.021),(.15,-.117),(.018,-.14)],al,1,.95)
wire('Kran angsa',[(2.21,3.,1.79),(2.21,3.,2.04),(2.17,2.94,2.12),(2.09,2.84,2.08),(2.09,2.84,2.02)],.014,al,162)
plant('potted_plant_02',(.46,3.43,.865),.64,165)
# Bed, pillows and a draped cover with modeled folds.
box('Partisi kepala ranjang',(-1.31,3.29,5.06),(2.55,.105,2.45),soffit,155)
box('Dipan',(-1.24,2.07,4.09),(1.61,2.02,.24),wood,158,bevel=.04)
for x in [-1.91,-.55]:
    for y in [1.19,2.93]:box('Kaki ranjang',(x,y,3.96),(.11,.11,.22),wood,158,bevel=.012)
box('Kasur katun',(-1.24,2.07,4.30),(1.57,2.,.23),sheets,159,bevel=.10)
box('Sandaran kayu',(-1.24,3.115,4.39),(1.68,.075,.82),wood,160,bevel=.035)
for j,x in enumerate([-1.64,-.85]):
    ob=box('Bantal ranjang',(x,2.75,4.49),(.69,.41,.17),linen,161,bevel=.079);ob.rotation_euler.z=.04*(-1)**j
vs=[];fs=[]
for i in range(43):
    x=-2.11+i*1.74/42;drop=max(0,abs(x+1.24)-.79)
    for j in range(22):
        y=1.0+j*.94/21;z=4.463-2.65*drop+.009*sin(i*.80+.56*j)+.006*cos(.7*j)
        vs.append((x,y+.012*sin(i*.76),z))
        if i and j:
            k=i*22+j;fs.append((k-23,k-1,k,k-22))
cover=mesh('Selimut lipit',vs,fs,throw,162)
for f in cover.data.polygons:f.use_smooth=True
box('Nakas',(.018,2.80,4.12),(.45,.43,.49),wood,161,bevel=.026)
bowl('Vas nakas',.015,2.8,4.37,[(.06,0),(.095,.075),(.07,.155),(.043,.19),(.038,.188)],ceramic)
for i in range(5):
    wire('Ranting vas',[(.015,2.8,4.54),(.02+i*.006,2.79,4.65),(.02+.10*cos(i*2),2.8+.08*sin(i*2),4.75+.025*i)],.004,wood,164)
box('Cetak kamar',(-1.23,3.217,5.35),(.80,.046,.65),wood,161,bevel=.008)
box('Kertas gambar',(-1.23,3.189,5.35),(.74,.012,.59),sheets,161)
for i,(x,h) in enumerate([(-1.43,.21),(-1.28,.35),(-1.13,.15),(-.98,.27)]):
    box('Bidang cetak',(x,3.179,5.19+h/2),(.105,.006,h),bookcols[i%3],161)
area('Lampu baca',(.22,2.90,5.22),(-1.18,2.4,4.41),28,(1,.73,.48),.35,163)
plant('potted_plant_04',(1.87,2.87,3.87),.88,165)

# Upstairs bathroom with a shower, open entrance, vanity, WC and shallow grout joints.
box('Sekat kamar mandi',(.53,4.98,5.03),(.12,2.54,2.34),plaster,156)
box('Ambang kamar mandi',(1.55,3.57,3.889),(2.03,.10,.055),stone,157)
flooring('Ubin mandi',.61,2.59,3.61,6.15,3.888,.30,stone,158)
for i in range(8):
    for j in range(12):
        x=.60+(i+.5)*.25
        box('Keramik bilik',(x,6.123,3.90+(j+.5)*.165),(.247,.027,.162),teal,158,bevel=.002)
for i in range(10):
    for j in range(7):
        box('Ubin sisi mandi',(2.587,3.65+(i+.5)*.247,3.90+(j+.5)*.215),(.02,.244,.212),cream,158,bevel=.002)
box('Kabinet wastafel',(2.28,4.58,4.47),(.51,.88,.51),wood,161,bevel=.018)
box('Meja wastafel',(2.28,4.58,4.76),(.57,.96,.065),stone,161,bevel=.015)
bowl('Wastafel',2.27,4.56,4.79,[(.09,0),(.16,.04),(.22,.13),(.224,.15),(.21,.155),(.195,.128),(.115,.04),(.025,.022)],ceramic,.91,1.18)
wire('Kran wastafel',[(2.47,4.59,4.79),(2.47,4.59,5.01),(2.43,4.59,5.04),(2.34,4.59,5.04)],.011,al,162)
mirror=base('Cermin perak',(.87,.90,.91),.025,1)
box('Bingkai cermin',(2.55,4.60,5.46),(.06,.79,.90),wood,160,bevel=.023)
box('Cermin',(2.514,4.60,5.46),(.012,.74,.85),mirror,161,bevel=.012)
box('Tangki kloset',(.92,5.98,4.48),(.36,.15,.43),ceramic,161,bevel=.065)
bowl('Kloset duduk',.93,5.70,3.902,[(.14,0),(.16,.05),(.115,.19),(.205,.32),(.209,.39),(.18,.405),(.145,.38),(.105,.28),(.04,.235)],ceramic,.90,1.32)
rod('Rel pancuran',(1.91,6.055,4.82),(1.91,6.055,5.86),.013,al,161)
wire('Leher pancuran',[(1.91,6.05,5.77),(1.91,6.04,5.92),(1.91,5.83,5.95),(1.91,5.78,5.90)],.013,al,162)
bowl('Kepala pancuran',1.91,5.78,5.85,[(.065,0),(.10,.011),(.102,.036),(.025,.055)],al)
for x in [1.78,2.03]:rod('Kenop mandi',(x,6.105,4.96),(x,6.055,4.96),.041,al,161)
rod('Batang handuk',(.64,4.60,5.03),(.64,5.16,5.03),.012,al,161)
box('Lipat handuk',(.66,4.88,4.83),(.039,.38,.41),towel,162,bevel=.017)
area('Lampu kamar mandi',(1.58,4.81,6.07),(1.66,5.36,4.13),77,(1,.86,.70),.86,161)
# Actual skylight, shaft reveals, stair flight and guard around the floor opening.
for x in void_x:
    box('Tepi sumur cahaya',(x,4.65,6.62+.08*x),(.09,2.38,.63+.16*x),soffit,165)
for y in void_y:
    box('Bibir sumur cahaya',(-1.535,y,6.58),(1.88,.085,.51),soffit,165)
sx=-1.535;sy=sum(void_y)/2;sl=.16
# Single thin optical surface; the frame models the full laminated unit's depth.
roofglass=glass.copy();roofglass.name='Kaca laminasi skylight'
roofnt=roofglass.node_tree;fresnel=next(n for n in roofnt.nodes if n.type=='FRESNEL')
fresnel.inputs['IOR'].default_value=1.42
vs=[(x,y,7.18+sl*x) for x,y in [(sx-.99,sy-1.28),(sx-.99,sy+1.28),(sx+.99,sy+1.28),(sx+.99,sy-1.28)]]
glassroof=mesh('Kaca skylight',vs,[(0,1,2,3)],roofglass,170)
for x in [sx-.97,sx,sx+.97]:
    box('Profil skylight',(x,sy,7.20+sl*x),(.055,2.58,.08),al,169,bevel=.009)
for y in [sy-1.27,sy,sy+1.27]:
    bar=box('Palang skylight',(sx,y,7.20+sl*sx),(2.0,.052,.07),al,169,bevel=.008);bar.rotation_euler.y=-math.atan(sl)
for j in range(17):
    first=j<9;i=j if first else j-9
    x=-1.95 if first else -1.13
    y=3.49+.245*i if first else 5.45-i*.245
    z=.87+(j+1)*.176
    box('Pijakan tangga dalam',(x,y,z-.055),(.78,.27,.11),wood,158+j//3,bevel=.012)
box('Bordes',(-1.54,5.75,2.40),(1.65,.55,.12),wood,160,bevel=.012)
for y in [3.50,4.10,4.70,5.30,5.81]:
    rod('Tiang pengaman',(-.58,y,3.87),(-.58,y,4.77),.015,iron,165)
rod('Susur void',(-.58,3.47,4.78),(-.58,5.86,4.78),.027,wood,166)
area('Pantulan langit void',(sx,sy,6.86),(sx-.20,sy-.38,.86),195,(.84,.92,1),1.52,166)
area('Cahaya dari bukaan depan',(.2,-.20,2.83),(-.09,2.,1.43),85,(.91,.93,1),2.5,160)
area('Cahaya jendela kamar',(-.31,.32,5.69),(-1.2,2.62,4.24),85,(.90,.94,1),1.75,162)

# Finish the soffit and scuff-resistant plinth; furnish the close camera angles.
surround('Plafon bawah',-2.64,2.64,.0,6.2,3.572,.045,soffit,155)
box('Tanah gang dan ambang',(0,0,-.56),(120,75,.44),dirt)
for i,(x,y,w,d) in enumerate([(-11,3.03,16.1,6.8),(10.74,3.03,15.75,6.8)]):
    box('Tapak tetangga',(x,y,-.12),(w,d,.28),dirty)
for x in [-2.56,2.56]:
    box('Plint ruang',(x,1.59,.923),(.044,3.04,.12),wood,163,bevel=.004)
for x in [-2.30,-.61]:
    box('Lengan dipan sofa',(x,1.97,1.36),(.135,.76,.27),cushion,161,bevel=.064)
for x in [-2.18,-.71]:
    for y in [1.70,2.19]:
        rod('Kaki sofa',(x,y,.86),(x,y,.97),.035,wood,160)
# A soft cushion with a sewn edge follows the same inflated outline on each side.
def pillow(x,y,z,w,d,h,angle,mat):
    vs=[];fs=[];perimeter=[]
    for i in range(40):
        a=2*pi*i/40
        px=math.copysign(abs(cos(a))**.47,cos(a))*w/2
        pz=math.copysign(abs(sin(a))**.47,sin(a))*h/2
        perimeter.append((px,pz))
    for radius,depth in [(.005,-.92),(.55,-1),(.90,-.70),(1,0),(.9,.70),(.55,1),(.005,.92)]:
        for px,pz in perimeter:vs.append((px*radius,depth*d*.5,pz*radius))
    for j in range(6):
        for k in range(40):fs.append((40*j+k,40*j+(k+1)%40,40*j+(k+1)%40+40,40*j+k+40))
    ob=mesh('Bantal hias jahit',vs,fs,mat,164);ob.location=(x,y,z);ob.rotation_euler=(.16,angle,.05)
    for poly in ob.data.polygons:poly.use_smooth=True
pillow(-2.04,1.982,1.62,.37,.20,.36,-.13,throw)
pillow(-.91,2.01,1.59,.39,.19,.31,.22,towel)
# A woven runner and fringe give the floor a fine-scale textile surface.
rug=base('Tikar pandan',(.36,.268,.151),.84)
rt=rug.node_tree;coord=rt.nodes.new('ShaderNodeTexCoord');wv=rt.nodes.new('ShaderNodeTexWave')
wv.inputs['Scale'].default_value=126;rt.links.new(coord.outputs['Object'],wv.inputs[0])
ramp2=rt.nodes.new('ShaderNodeValToRGB');rt.links.new(wv.outputs['Fac'],ramp2.inputs[0])
ramp2.color_ramp.elements[0].color=(.27,.18,.102,1);ramp2.color_ramp.elements[1].color=(.47,.345,.215,1)
rt.links.new(ramp2.outputs[0],rt.nodes.get('Principled BSDF').inputs['Base Color'])
box('Tikar keluarga',(-1.40,1.20,.872),(1.84,.91,.012),rug,164,bevel=.006)
for i in range(35):
    x=-2.27+i*.051
    rod('Rumbai tikar',(x,.745,.872),(x+.005*cos(i),.695+.009*sin(i),.872),.004,linen,164)
# Teacup and plate, wall shelf and task light.
def cup(x,y,z,r,mat):
    bowl('Cangkir glasir',x,y,z,[(.002,0),(.66*r,0),(.92*r,.14*r),(r,1.96*r),(.90*r,2*r),(.84*r,1.83*r),(.57*r,.24*r),(.002,.23*r)],mat)
    wire('Telinga cangkir',[(x+r*.85,y,z+r*1.6),(x+r*1.65,y,z+r*1.5),(x+r*1.64,y,z+r*.70),(x+r*.87,y,z+r*.50)],r*.11,mat,164)
cup(-1.76,.89,1.256,.045,ceramic)
box('Rak gelas dinding',(1.48,2.94,2.14),(1.46,.19,.035),wood,161,bevel=.006)
for k in range(3):cup(1.14+k*.24,2.935,2.158,.041+k*.003,ceramic if k!=1 else oldpaint)
for k in range(3):
    bowl('Piring saji',1.98,2.94,2.159+k*.013,[(.034,.0),(.085,.005),(.091,.016),(.083,.018),(.048,.007)],ceramic)
area('Pantulan meja dapur',(1.6,2.70,2.26),(1.59,2.82,1.78),9,(1,.84,.66),.58,163)
# Fittings in the shower and visible evidence of the stairwell depth.
for x,h in [(1.56,.17),(1.69,.136)]:
    bowl('Botol sabun',x,5.99,4.73,[(.028,0),(.036,.015),(.035,h*.78),(.016,h*.89),(.015,h)],oldpaint)
box('Rak sabun',(1.64,6.02,4.71),(.38,.19,.032),wood,162,bevel=.009)
box('Saluran pancuran',(1.91,5.75,3.901),(.23,.12,.008),al,163,bevel=.009)
for i in range(7):box('Celah drain',(1.825+i*.028,5.75,3.906),(.011,.078,.004),black,163)
for y in [3.96,5.26]:
    box('Tarikan kabinet mandi',(2.005,y+.21 if y<4 else y-.41,4.62),(.023,.13,.016),al,163)
box('Bata ekspos bordes',(-1.51,5.97,4.09),(1.84,.073,4.40),brick,160)
for x in [-2.34,-.72]:
    box('Bingkai sumur', (x,5.915,4.14),(.038,.035,4.3),wood,161)
for i in range(5):
    box('Sirip lampu tangga',(-2.50,4.16+i*.31,1.61+i*.24),(.042,.17,.048),iron,163)
# Hemmed bedspread. The thin edge and contrast stitching catch raking light.
mod=cover.modifiers.new('Tebal selimut','SOLIDIFY');mod.thickness=.009
for j in [1,2,19,20]:
    pts=[tuple(cover.data.vertices[i*22+j].co+Vector((0,0,.003))) for i in range(0,43,2)]
    wire('Jahitan selimut',pts,.0023,linen,163)


def smooth(a,b,x):
    u=max(0,min(1,(x-a)/(b-a)))
    return u*u*(3-2*u)

def interpolate(keys,t):
    """Cubic Hermite motion; monotone tangents avoid overshoot in tight doorways."""
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(i for i in range(len(keys)-1) if t<=keys[i+1][0])
    a,b=keys[i:i+2];d=b[0]-a[0];u=(t-a[0])/d
    def tangent(i,k):
        j=max(0,i-1);l=min(i+1,len(keys)-1)
        if j==i or l==i:return (keys[l][k]-keys[j][k])/(keys[l][0]-keys[j][0])
        left=(keys[i][k]-keys[j][k])/(keys[i][0]-keys[j][0])
        right=(keys[l][k]-keys[i][k])/(keys[l][0]-keys[i][0])
        return 2*left*right/(left+right) if left*right>0 else 0
    return [(2*u**3-3*u*u+1)*a[k]+(u**3-2*u*u+u)*d*tangent(i,k)
            +(-2*u**3+3*u*u)*b[k]+(u**3-u*u)*d*tangent(i+1,k) for k in range(1,len(a))]

# Position, aim and focal length. The first move is continuous from the street,
# over the construction, back down to the doorway, and into the living space.
exterior=[
 (0,6.7,-10.8,5.9,0,2.2,.95,27),
 (4.8,5.8,-10.3,6.6,0,1.95,1.06,28),
 (10.3,3.0,-9.7,9.8,0,2.4,1.74,27),
 (16.7,-2.85,-9.6,10.5,0,2.30,2.75,26),
 (22.8,-5.4,-10.95,8.6,0,1.45,3.35,26),
 (28.2,-2.7,-11.35,5.84,0,.81,3.50,26),
 (32.9,2.35,-10.8,3.27,.18,.60,3.27,26),
 (35.9,2.35,-7.9,2.52,.68,.65,2.70,24),
 (38,1.55,-2.32,2.39,1.23,1.04,2.14,19),
 (39.4,1.47,.47,2.34,-.25,1.96,1.94,16),
 (41.4,1.22,1.0,2.28,-1.38,2.07,1.85,17),
 (43.1,-.02,.61,2.16,1.07,2.77,1.93,16),
 (44.35,-.20,.72,2.13,1.67,2.82,1.92,18)]
bedroom=[
 (44.04,1.65,.56,5.29,-1.23,2.48,4.71,19),
 (46.0,1.27,.48,5.22,-1.30,2.44,4.69,20),
 (48.44,.80,.51,5.13,-1.27,2.51,4.68,21)]
bathroom=[
 (48.14,.96,3.37,5.20,1.61,5.40,4.86,16),
 (50.0,1.11,3.61,5.18,1.94,5.28,4.91,15),
 (51.92,1.37,3.77,5.25,2.0,5.45,5.04,16)]
atrium=[
 (51.62,-.25,3.66,4.94,-1.55,5.19,4.19,16),
 (53.30,-1.24,3.76,4.66,-1.73,5.45,5.14,17),
 (55.16,-1.53,3.90,4.68,-1.50,4.89,6.83,17)]
reveal=[
 (54.86,3.0,-8.25,1.69,-.20,.30,3.65,22),
 (58.5,3.57,-8.95,2.35,-.10,.51,3.64,23),
 (63.0,4.55,-10.1,3.73,-.04,.82,3.51,25),
 (68.3,4.86,-11.8,5.36,.05,1.23,3.34,27),
 (75,4.30,-13.20,7.87,.06,1.84,3.01,27.5)]
shots=[exterior,bedroom,bathroom,atrium,reveal]
def camera_pose(keys,t):
    x,y,z,ax,ay,az,lens=interpolate(keys,t)
    camera.location=(x,y,z);camera.rotation_euler=(Vector((ax,ay,az))-camera.location).to_track_quat('-Z','Y').to_euler()
    camdata.lens=lens
timeline=[(0,1),(3.1,20),(7.3,48),(10,64),(14,86),(20.8,120),
          (22.1,147),(24.6,156),(27.2,168),(31.5,186),(35.5,204),(38,218),(75,294)]
for ob in list(sc.objects):
    # Delay facade glass until the plaster and roof have finished.
    if ob.name.startswith(('Kaca jendela','Rel horizontal','Kusen aluminium','Handle kait')):
        for i,(obj,start,end) in enumerate(items):
            if ob==obj:items[i]=(obj,start+9,end);break
parts=[]
for obj,start,end in items:
    grow=0
    if obj.name.startswith(('Kolom beton','Kolom dasar','Poer setempat','Sloof','Pondasi teras')):grow=4
    elif obj.name.startswith(('Bata ','Bilahan ','Tiang pagar')):grow=1.5
    elif obj.name.startswith(('Dinding privasi','Belakang','Ambang atas','Pipi ','Dada lantai','Kolom pintu','Dinding kanan pintu','Lintel ')):grow=2.5
    if grow:
        parts.append((obj,start,grow,obj.location.z,obj.dimensions.z,obj.scale.z))
lights=[(o,o.data.energy) for o in sc.objects if o.type=='LIGHT']
def phase(t):
    age=interpolate(timeline,t)[0]
    for o,start,end in items:o.hide_render=not start<=age<end
    for o,start,d,z,h,sz in parts:
        u=max(.001,smooth(start,start+d,age));o.location.z=z-h*(1-u)*.5;o.scale.z=sz*u
    # The sliding door opens to receive the camera and closes as dusk falls.
    door=smooth(35.2,38.5,t)*(1-smooth(55.4,59.7,t))
    for o,origin in door_parts:o.location.x=origin.x-1.08*door
    twilight=smooth(54.8,71,t)
    bg.inputs['Strength'].default_value=.93-.62*twilight
    sky_bg.inputs['Strength'].default_value=1.14-.53*twilight
    sc.view_settings.exposure=.10
    for o,w in lights:
        name=o.name
        if name.startswith(('Pantulan langit','Cahaya dari','Cahaya jendela')):
            intensity=1-.63*twilight
        elif name.startswith('Pijar gang'):intensity=.25+.75*smooth(58,64,t)
        else:
            at=58 if name.startswith('Lampu ruang') else 61 if name.startswith(('Lampu dapur','Bohlam')) else 64 if name.startswith(('Lampu baca','Lampu kamar')) else 66 if name.startswith('Wall wash') else 68
            intensity=.13+.87*max(smooth(35,38,t)*(1-smooth(54.85,55.15,t)),smooth(at,at+3.7,t))
        o.data.energy=w*intensity
    warm.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.30+2.7*max(smooth(35,38,t)*(1-smooth(54.85,55.15,t)),smooth(60,65,t))
import subprocess,os
chunk,samples,percent,out=sys.argv[sys.argv.index('--')+1:]
sc.cycles.samples=int(samples);sc.render.resolution_percentage=int(percent)
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.055
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=99
sc.render.use_persistent_data=True
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
def render_key(keys,t,file):
    camera_pose(keys,t);sc.render.filepath=str(file);bpy.ops.render.render(write_still=True)
a,*b=map(int,chunk.split('-'));end=b[0] if b else a;times={}
for frame in range(a,end+1):
    t=(frame-1)/30;sc.frame_set(frame);phase(t);file=out/f'f{frame:04d}.jpg'
    started=time.monotonic();index=max(i for i,keys in enumerate(shots) if keys[0][0]<=t)
    if index and t<shots[index-1][-1][0]:
        # Short editorial dissolves between moving interior detail shots.
        old=out/'outgoing.jpg';new=out/'incoming.jpg'
        render_key(shots[index-1],t,old);render_key(shots[index],t,new)
        alpha=smooth(shots[index][0][0],shots[index-1][-1][0],t)
        script="from PIL import Image;import sys; a,b,c,t=sys.argv[1:];Image.blend(Image.open(a),Image.open(b),float(t)).save(c,quality=99,subsampling=0)"
        subprocess.run(['/usr/bin/python3','-c',script,str(old),str(new),str(file),str(alpha)],check=True)
        old.unlink();new.unlink()
    else:render_key(shots[index],t,file)
    times[frame]=round(time.monotonic()-started,3)
    (out/'timings.json').write_text(json.dumps({'blender':bpy.app.version_string,'engine':sc.render.engine,'samples':sc.cycles.samples,'percent':int(percent),'seconds':times}))
