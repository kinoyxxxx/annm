import bpy, math, os, sys, random
from mathutils import Vector
random.seed(7)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=argv[0] if argv else 'still'

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for d in (bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights):
    pass
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=300
scene.render.fps=30
scene.render.resolution_x=1080; scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples=16
    scene.eevee.use_shadow_jitter_viewport=True
except Exception: pass
for attr,val in [('use_bloom',True),('use_ssr',True),('use_ssr_refraction',True),('use_gtao',True),('gtao_distance',3.0),('use_soft_shadows',True),('shadow_cube_size','1024'),('shadow_cascade_size','1024')]:
    try: setattr(scene.eevee,attr,val)
    except Exception: pass
try:
    scene.eevee.ray_tracing_options.use_denoise=True
except Exception: pass
scene.view_settings.view_transform='Filmic'; scene.view_settings.look='Medium Contrast'; scene.view_settings.exposure=-0.28

# ---------- materials ----------
def mat(name,color,rough=0.85,metal=0.0,noise_scale=0,bump=0.0,color2=None,emit=None,emit_str=0.0,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if alpha<1:
        bs.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception:
            try: m.blend_method='BLEND'
            except Exception: pass
    if emit:
        try:
            bs.inputs['Emission Color'].default_value=(*emit,1); bs.inputs['Emission Strength'].default_value=emit_str
        except Exception:
            bs.inputs['Emission'].default_value=(*emit,1)
    if noise_scale:
        nt=m.node_tree
        tex=nt.nodes.new('ShaderNodeTexCoord'); noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=noise_scale; noise.inputs['Detail'].default_value=6; noise.inputs['Roughness'].default_value=0.75
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        c2=color2 or tuple(min(1,c*1.18) for c in color)
        ramp.color_ramp.elements[0].color=(*tuple(c*0.82 for c in color),1)
        ramp.color_ramp.elements[1].color=(*c2,1)
        nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
        if bump:
            b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=0.03
            nt.links.new(noise.outputs['Fac'],b.inputs['Height']); nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    return m

def brick_mat(name,color,mortar,scale=4.0,rough=0.9):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    tex=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,scale)
    br=nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value=(*color,1); br.inputs['Color2'].default_value=(*tuple(c*0.94 for c in color),1)
    br.inputs['Mortar'].default_value=(*mortar,1); br.inputs['Scale'].default_value=2.2
    br.inputs['Mortar Size'].default_value=0.012; br.inputs['Brick Width'].default_value=0.42; br.inputs['Row Height'].default_value=0.16
    noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=7; noise.inputs['Detail'].default_value=5
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs['Fac'].default_value=0.25
    bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.35; bump.inputs['Distance'].default_value=0.02
    nt.links.new(tex.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],br.inputs['Vector'])
    nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
    nt.links.new(br.outputs['Color'],mix.inputs['Color1']); nt.links.new(noise.outputs['Color'],mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'],bs.inputs['Base Color'])
    nt.links.new(br.outputs['Fac'],bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

M={}
M['white_brick']=brick_mat('white_brick',(0.86,0.83,0.78),(0.78,0.76,0.72),3.0,0.82)
M['plaster']=mat('plaster',(0.88,0.85,0.80),0.85,noise_scale=6,bump=0.25)
M['plaster_warm']=mat('plaster_warm',(0.90,0.85,0.76),0.9,noise_scale=5,bump=0.3)
M['concrete']=mat('concrete',(0.55,0.54,0.51),0.92,noise_scale=8,bump=0.5,color2=(0.68,0.67,0.63))
M['concrete_dark']=mat('concrete_dark',(0.36,0.36,0.35),0.95,noise_scale=9,bump=0.5)
M['asphalt_wet']=mat('asphalt_wet',(0.045,0.05,0.055),0.22,noise_scale=14,bump=0.35,color2=(0.20,0.21,0.22))
M['soil']=mat('soil',(0.23,0.18,0.13),1.0,noise_scale=10,bump=0.6)
M['gravel']=mat('gravel',(0.45,0.43,0.40),1.0,noise_scale=40,bump=0.8)
M['wood']=mat('wood',(0.55,0.34,0.17),0.72,noise_scale=18,bump=0.3,color2=(0.78,0.56,0.33))
M['wood_dark']=mat('wood_dark',(0.38,0.25,0.15),0.8,noise_scale=14,bump=0.3)
M['roof_tile']=brick_mat('roof_tile',(0.55,0.30,0.20),(0.35,0.20,0.15),2.0,0.9)
M['alu']=mat('alu',(0.28,0.30,0.32),0.4,metal=0.85)
M['glass']=mat('glass',(0.75,0.85,0.88),0.06,metal=0.1,alpha=0.28,emit=(1.0,0.72,0.42),emit_str=0.0)
M['glass_warm']=mat('glass_warm',(1.0,0.78,0.50),0.4,emit=(1.0,0.66,0.34),emit_str=0.0)
M['old_wall']=mat('old_wall',(0.58,0.54,0.47),0.95,noise_scale=4,bump=0.6,color2=(0.55,0.52,0.46))
M['old_wall2']=mat('old_wall2',(0.50,0.48,0.43),0.95,noise_scale=3.5,bump=0.7,color2=(0.45,0.44,0.40))
M['old_roof']=mat('old_roof',(0.42,0.26,0.19),0.95,noise_scale=8,bump=0.5)
M['leaf']=mat('leaf',(0.05,0.16,0.07),0.9,noise_scale=9,bump=0.4,color2=(0.20,0.42,0.18))
M['leaf2']=mat('leaf2',(0.07,0.22,0.09),0.85,noise_scale=11,bump=0.4,color2=(0.28,0.52,0.22))
M['pot']=mat('pot',(0.16,0.15,0.14),0.9,noise_scale=6,bump=0.3)
M['interior_wall']=mat('interior_wall',(0.96,0.90,0.80),0.9,noise_scale=5,bump=0.15)
M['sofa']=mat('sofa',(0.45,0.50,0.52),0.95,noise_scale=16,bump=0.3)
M['curtain']=mat('curtain',(0.92,0.88,0.80),0.95,alpha=0.85)
M['black']=mat('black',(0.05,0.05,0.06),0.7)
M['lamp']=mat('lamp',(1,0.85,0.6),0.5,emit=(1,0.72,0.42),emit_str=0.0)

ANIM=[]  # (obj, t0, t1, mode)
def reg(o,t0,t1,mode='grow'):
    if t0 is not None: ANIM.append((o,t0,t1,mode))
    return o

def box(name,loc,dims,material,rot=(0,0,0),bevel=0.008,t=None,mode='grow'):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dims; o.rotation_euler=rot
    if bevel>0:
        mod=o.modifiers.new('bev','BEVEL'); mod.width=min(bevel,min(dims)*0.45); mod.segments=2
    if material: o.data.materials.append(material)
    if t: reg(o,t[0],t[1],mode)
    return o

def cyl(name,loc,radius,depth,material,rot=(0,0,0),verts=20,t=None,mode='grow'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    if t: reg(o,t[0],t[1],mode)
    return o

def sphere(name,loc,scale,material,t=None,mode='pop',subdiv=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    # roughen
    for v in o.data.vertices:
        n=v.co.normalized(); v.co+=n*random.uniform(-0.06,0.06)*max(scale)
    if material: o.data.materials.append(material)
    if t: reg(o,t[0],t[1],mode)
    return o

# ---------- environment (always present) ----------
# street foreground + alley left going back
box('street',(0,-7.5,-0.06),(26,11,0.12),M['asphalt_wet'],bevel=0)
box('alley',(-5.6,6,-0.05),(3.4,20,0.1),M['asphalt_wet'],bevel=0)
box('sidewalk_r',(5.2,-2.2,-0.02),(6,3.4,0.16),M['concrete_dark'],bevel=0.01)
# drainage channel along alley
box('drain',(-3.85,3,0.01),(0.35,16,0.05),M['black'],bevel=0)
box('drain_water',(-3.85,3,0.045),(0.26,16,0.02),mat('drainw',(0.08,0.12,0.14),0.05,metal=0.3),bevel=0)
# empty lot soil
box('lot',(0.4,2.2,0.02),(7.2,7.6,0.08),M['soil'],bevel=0)
for i in range(26):
    sphere(f'lot_stone{i}',(random.uniform(-2.8,3.6),random.uniform(-1,5.4),0.08),(random.uniform(.04,.12),)*3,M['gravel'],subdiv=1)
for i in range(14):
    sphere(f'lot_grass{i}',(random.uniform(-2.8,3.6),random.uniform(-1,5.4),0.14),(0.16,0.16,0.12),M['leaf'],subdiv=1)

def neighbor(name,cx,cy,w,d,h,material,roof_h=1.1,rot_z=0):
    g=[]
    g.append(box(name+'_body',(cx,cy,h/2),(w,d,h),material,rot=(0,0,rot_z),bevel=0.02))
    # pitched roof prism via rotated box slabs
    for s in (-1,1):
        g.append(box(name+f'_roof{s}',(cx,cy+s*d*0.24,h+roof_h*0.42),(w+0.5,d*0.62,0.09),M['old_roof'],rot=(s*math.radians(32),0,rot_z),bevel=0.01))
    # windows dark + frames on front (-y) and side
    for i in range(3):
        for j in range(2):
            wx=cx-w/2+ (i+0.5)*w/3; wz=1.1+j*1.9
            if wz<h-0.4:
                box(name+f'_win{i}{j}',(wx,cy-d/2-0.03,wz),(0.62,0.06,1.05),M['black'],bevel=0.005)
                box(name+f'_winf{i}{j}',(wx,cy-d/2-0.06,wz+0.56),(0.72,0.05,0.07),M['wood_dark'],bevel=0.003)
    return g

# right neighbor tight, left/back alley neighbors receding
neighbor('nb_r',6.4,2.6,4.6,7,5.2,M['old_wall'],1.2)
neighbor('nb_l1',-6.9,3.5,3.6,6,5.6,M['old_wall2'],1.3)
neighbor('nb_l2',-7.1,9.5,3.8,5.5,6.4,M['old_wall'],1.4)
neighbor('nb_l3',-7.3,15,4,5.5,7.2,M['old_wall2'],1.5)
neighbor('nb_back',1.5,10.5,9,4,7.5,M['old_wall2'],1.6)
# awning right neighbor
box('nb_r_awning',(5.0,-0.6,2.7),(2.6,1.4,0.06),M['concrete_dark'],rot=(math.radians(14),0,0),bevel=0.005)
# power pole + wires
cyl('pole',(-7.2,-6.2,3.6),0.09,7.2,M['concrete_dark'])
box('pole_cross',(-7.2,-6.2,6.7),(1.4,0.08,0.08),M['wood_dark'])
def wire(p1,p2,sag=0.7):
    cu=bpy.data.curves.new('wire','CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.008; cu.bevel_resolution=2
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    mid=tuple((a+b)/2 for a,b in zip(p1,p2)); mid=(mid[0],mid[1],mid[2]-sag)
    for bp,co in zip(sp.bezier_points,[p1,mid,p2]):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    o=bpy.data.objects.new('wire',cu); bpy.context.collection.objects.link(o); o.data.materials.append(M['black'])
    return o
for i,dx in enumerate((-0.45,0.1,0.6)):
    wire((-7.2+dx,-6.2,6.7),(7.5,4+i*1.5,7.6),0.9)
    wire((-7.2+dx,-6.2,6.7),(-8,14,8.4),0.8)
    wire((-7.2+dx,-6.2,7.15),(3.4,5.5,7.0),0.55)

# ---------- house ----------
# footprint: x -2.6..2.9 (w5.5), y -0.9..4.6 (d5.5), platform top z0.8
HX0,HX1=-2.6,2.9; HY0,HY1=-0.9,4.6; PZ=0.8
# stage1 foundation/platform/stairs/planter
box('platform',(0.15,1.85,PZ/2),(6.1,6.3,PZ),M['concrete'],bevel=0.02,t=(35,75))
box('platform_top',(0.15,1.85,PZ+0.03),(6.2,6.4,0.07),M['concrete'],bevel=0.01,t=(60,85))
for i in range(3):
    box(f'step{i}',(2.15,-1.75-i*0.34,0.62-i*0.21),(1.7,0.36,0.16),M['concrete'],bevel=0.01,t=(70+i*6,95+i*6))
box('planter_front',(-0.9,-1.25,0.55),(3.6,0.55,0.5),M['concrete'],bevel=0.015,t=(185,215))
box('planter_side',(2.35,-0.35,0.55),(1.15,1.5,0.5),M['concrete'],bevel=0.015,t=(190,220))
box('planter_soil_f',(-0.9,-1.25,0.82),(3.45,0.42,0.05),M['gravel'],bevel=0.005,t=(200,225))
box('planter_soil_s',(2.35,-0.35,0.82),(1.0,1.35,0.05),M['gravel'],bevel=0.005,t=(205,230))

# walls floor1 z .8..3.7, floor2 3.7..6.5 ; build as panels leaving window openings front/side
def wall_panel(name,loc,dims,material,t):
    return box(name,loc,dims,material,bevel=0.006,t=t)
# side wall x=HX0 (alley facade) with window band: segments
# floor1 side: lower sill, upper lintel, pillars between windows (windows y .2..2.6)
wall_panel('w_side1_low',(HX0,1.85,PZ+0.55),(0.18,5.5,1.1),M['white_brick'],(85,125))
wall_panel('w_side1_top',(HX0,1.85,3.35),(0.18,5.5,0.7),M['white_brick'],(105,145))
wall_panel('w_side1_back',(HX0,3.9,2.25),(0.18,1.4,2.9),M['white_brick'],(85,130))
wall_panel('w_side1_front',(HX0,-0.55,2.25),(0.18,0.7,2.9),M['white_brick'],(85,130))
# floor2 side windows y .0..2.8 taller
wall_panel('w_side2_low',(HX0,1.85,4.25),(0.18,5.5,1.1),M['white_brick'],(120,160))
wall_panel('w_side2_top',(HX0,1.85,6.15),(0.18,5.5,0.7),M['white_brick'],(140,175))
wall_panel('w_side2_back',(HX0,3.95,5.1),(0.18,1.3,2.8),M['white_brick'],(120,165))
wall_panel('w_side2_front',(HX0,-0.55,5.1),(0.18,0.7,2.8),M['white_brick'],(120,165))
# front wall y=HY0: right solid part + left window area pillars
wall_panel('w_front1_r',(1.95,HY0,2.25),(1.9,0.18,2.9),M['white_brick'],(90,135))
wall_panel('w_front1_low',(-1.15,HY0,PZ+0.55),(2.9,0.18,1.1),M['white_brick'],(90,130))
wall_panel('w_front1_top',(-1.15,HY0,3.35),(2.9,0.18,0.7),M['white_brick'],(110,150))
wall_panel('w_front2_r',(1.95,HY0,5.1),(1.9,0.18,2.8),M['plaster'],(125,170))
wall_panel('w_front2_low',(-1.15,HY0,4.25),(2.9,0.18,1.1),M['white_brick'],(125,165))
wall_panel('w_front2_top',(-1.15,HY0,6.15),(2.9,0.18,0.7),M['plaster'],(145,180))
# right + back walls solid (privacy)
wall_panel('w_right',(HX1,1.85,3.65),(0.18,5.5,5.7),M['plaster'],(90,150))
wall_panel('w_back',(0.15,HY1,3.65),(5.5,0.18,5.7),M['plaster'],(95,155))
# floor slabs
box('slab1',(0.15,1.85,3.72),(5.9,5.9,0.22),M['plaster'],bevel=0.01,t=(130,160),mode='drop')
box('slab_roof_base',(0.15,1.85,6.55),(5.9,5.9,0.2),M['plaster'],bevel=0.01,t=(165,190),mode='drop')
# interior: floors, back interior wall glow panels, furniture silhouettes
box('int_floor1',(0.15,1.85,PZ+0.09),(5.2,5.2,0.05),M['wood'],bevel=0,t=(100,130))
box('int_floor2',(0.15,1.85,3.86),(5.2,5.2,0.05),M['wood'],bevel=0,t=(140,165))
box('int_glow1',(-0.2,3.2,2.2),(4.6,0.1,2.6),M['glass_warm'],bevel=0,t=(150,180),mode='pop')
box('int_glow2',(-0.2,3.2,5.05),(4.6,0.1,2.5),M['glass_warm'],bevel=0,t=(160,190),mode='pop')
# sofa + table + shelf silhouettes floor1, bed floor2
box('sofa_base',(-1.2,1.6,1.25),(1.9,0.8,0.55),M['sofa'],bevel=0.06,t=(175,200),mode='pop')
box('sofa_back',(-1.2,2.0,1.65),(1.9,0.22,0.75),M['sofa'],bevel=0.06,t=(178,203),mode='pop')
box('table',(-1.2,0.75,1.12),(1.1,0.55,0.08),M['wood_dark'],bevel=0.01,t=(180,205),mode='pop')
box('bed',(0.4,2.6,4.25),(1.7,2.2,0.5),mat('bedding',(0.88,0.86,0.82),0.95,noise_scale=12,bump=0.2),bevel=0.07,t=(185,210),mode='pop')
box('wardrobe',(2.2,3.6,5.0),(1.1,0.6,2.2),M['wood'],bevel=0.02,t=(188,212),mode='pop')

# windows: frames + glass + mullions, side & front, both floors
def window_unit(cx,cy,cz,w,h,axis,t):
    # axis 'x' = on side wall facing -x ; 'y' = front facing -y
    if axis=='x':
        box('win_glass',(cx,cy,cz),(0.05,w,h),M['glass'],bevel=0.002,t=t,mode='pop')
        for s in (-1,1):
            box('win_fr',(cx-0.03,cy+s*w/2,cz),(0.09,0.07,h+0.08),M['alu'],bevel=0.003,t=t,mode='pop')
            box('win_fr',(cx-0.03,cy,cz+s*h/2),(0.09,w+0.08,0.07),M['alu'],bevel=0.003,t=t,mode='pop')
        n=max(2,int(w/0.75))
        for i in range(1,n):
            box('win_mull',(cx-0.03,cy-w/2+i*w/n,cz),(0.07,0.05,h),M['alu'],bevel=0.002,t=t,mode='pop')
    else:
        box('win_glass',(cx,cy,cz),(w,0.05,h),M['glass'],bevel=0.002,t=t,mode='pop')
        for s in (-1,1):
            box('win_fr',(cx+s*w/2,cy-0.03,cz),(0.07,0.09,h+0.08),M['alu'],bevel=0.003,t=t,mode='pop')
            box('win_fr',(cx,cy-0.03,cz+s*h/2),(w+0.08,0.09,0.07),M['alu'],bevel=0.003,t=t,mode='pop')
        n=max(2,int(w/0.75))
        for i in range(1,n):
            box('win_mull',(cx-w/2+i*w/n,cy-0.03,cz),(0.05,0.07,h),M['alu'],bevel=0.002,t=t,mode='pop')
window_unit(HX0,1.35,2.45,2.5,1.5,'x',(150,180))
window_unit(HX0,1.35,5.3,2.7,1.6,'x',(165,195))
window_unit(-1.15,HY0,2.45,2.7,1.5,'y',(155,185))
window_unit(-1.15,HY0,5.3,2.7,1.6,'y',(170,200))
# entrance door front right under slat box
box('door',(1.55,HY0-0.04,1.95),(0.95,0.08,2.25),M['wood_dark'],bevel=0.01,t=(160,190),mode='pop')
cyl('door_handle',(1.22,HY0-0.12,1.95),0.025,0.28,M['alu'],rot=(0,0,0),t=(175,195),mode='pop')

# wood slat boxes protruding corner (front+side), both floors
def slat_box(cz,h,t):
    # front panel x 0.55..2.75 at y=-1.35 ; side panel y -1.35..0.75 at x=-3.05? corner wrap on right-front per concept: use front-right
    # front slats
    n=26
    for i in range(n):
        x=0.62+i*(2.05/(n-1))
        box('slat_f',(x,-1.32,cz),(0.045,0.05,h),M['wood'],bevel=0.004,t=(t[0]+i//3,t[1]),mode='grow')
    # side return slats (right side)
    n2=18
    for i in range(n2):
        y=-1.28+i*(1.55/(n2-1))
        box('slat_s',(2.78,y,cz),(0.05,0.045,h),M['wood'],bevel=0.004,t=(t[0]+i//3,t[1]),mode='grow')
    # frame rails
    for s in (-1,1):
        box('slat_rail_f',(1.65,-1.32,cz+s*h/2),(2.25,0.07,0.08),M['wood_dark'],bevel=0.005,t=t,mode='pop')
        box('slat_rail_s',(2.78,-0.5,cz+s*h/2),(0.07,1.7,0.08),M['wood_dark'],bevel=0.005,t=t,mode='pop')
    box('slat_mid_f',(1.65,-1.32,cz),(2.25,0.06,0.06),M['wood_dark'],bevel=0.004,t=t,mode='pop')
slat_box(2.45,1.75,(175,210))
slat_box(5.3,2.5,(190,228))

# roof: mono-pitch clay tile slab sloping down to front-left, big overhang + fascia
roof=box('roof_slab',(0.15,1.7,6.95),(6.9,7.0,0.16),M['plaster'],rot=(math.radians(-11),0,0),bevel=0.01,t=(195,230),mode='drop')
roof_top=box('roof_tiles',(0.15,1.62,7.12),(7.0,7.1,0.12),M['roof_tile'],rot=(math.radians(-11),0,0),bevel=0.01,t=(205,238),mode='drop')
# tile ridges rows along slope
for i in range(9):
    y=-1.55+i*0.78; z=7.12+ (1.62-y)*math.tan(math.radians(11)) +0.09
    cyl(f'tile_row{i}',(0.15,y,z),0.075,7.0,M['roof_tile'],rot=(0,math.radians(90),0),verts=12,t=(212+i*2,240+i*2),mode='pop')
box('roof_ridge',(0.15,-1.72,7.86),(7.0,0.22,0.16),M['roof_tile'],bevel=0.03,t=(225,248),mode='pop')

# plants in planters + pots
def plant(cx,cy,cz,s,t):
    cyl('pot',(cx,cy,cz+0.14*s),0.16*s,0.28*s,M['pot'],t=t,mode='pop')
    cyl('stem',(cx,cy,cz+0.45*s),0.025*s,0.5*s,M['wood_dark'],t=t,mode='grow')
    for i in range(6):
        ang=i*1.05+random.uniform(-0.3,0.3)
        lx=cx+math.cos(ang)*0.28*s; ly=cy+math.sin(ang)*0.28*s; lz=cz+(0.75+random.uniform(0,0.35))*s
        leaf=sphere('leaf',(lx,ly,lz),(0.30*s,0.10*s,0.16*s),M['leaf'] if i%2 else M['leaf2'],t=(t[0]+i*2,t[1]+i*2),mode='pop')
        leaf.rotation_euler=(random.uniform(-0.5,0.5),random.uniform(-0.4,0.4),ang)
    sphere('canopy',(cx,cy,cz+0.95*s),(0.26*s,0.26*s,0.24*s),M['leaf2'],t=t,mode='pop')
    sphere('canopy2',(cx+0.18*s,cy,cz+0.82*s),(0.20*s,0.20*s,0.18*s),M['leaf'],t=t,mode='pop')
for i,x in enumerate((-2.35,-1.65,-0.95,-0.25,0.45)):
    plant(x,-1.25,0.82,random.uniform(0.8,1.15),(215+i*4,245+i*4))
plant(2.0,-0.75,0.82,1.25,(222,252)); plant(2.65,0.05,0.82,1.0,(226,256))
# small tree left of house
cyl('tree_trunk',(-3.35,-0.4,1.1),0.07,2.2,M['wood_dark'],t=(220,250))
for i in range(16):
    sphere(f'tree_leaf{i}',(-3.35+random.uniform(-0.65,0.65),-0.4+random.uniform(-0.55,0.55),2.9+random.uniform(-0.55,0.75)),(random.uniform(.28,.45),)*3,M['leaf'] if i%2 else M['leaf2'],t=(230+i,258+i),mode='pop')
# wall lamp front
box('wall_lamp',(2.35,HY0-0.12,3.15),(0.14,0.1,0.2),M['lamp'],bevel=0.01,t=(215,240),mode='pop')

# ---------- lights / world / camera ----------
world=bpy.data.worlds.new('World'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes['Background']
bg.inputs[0].default_value=(0.32,0.52,0.78,1); bg.inputs[1].default_value=0.75
sun_data=bpy.data.lights.new('Sun','SUN'); sun_data.energy=3.2; sun_data.angle=math.radians(2)
sun=bpy.data.objects.new('Sun',sun_data); bpy.context.collection.objects.link(sun)
sun.rotation_euler=(math.radians(52),0,math.radians(-38))
def point(name,loc,energy,color):
    d=bpy.data.lights.new(name,'POINT'); d.energy=energy; d.color=color; d.shadow_soft_size=0.4
    o=bpy.data.objects.new(name,d); o.location=loc; bpy.context.collection.objects.link(o); return o
lamp1=point('int_lamp1',(-0.8,1.2,3.1),0,(1,0.72,0.42))
lamp2=point('int_lamp2',(-0.8,1.2,6.0),0,(1,0.72,0.42))
lamp3=point('porch_lamp',(2.35,-1.5,3.15),0,(1,0.75,0.45))
lamp4=point('planter_lamp',(-1.2,-1.9,1.1),0,(1,0.78,0.5))
amb=point('dusk_fill',(-6,-8,6),120,(0.55,0.68,0.95))

cam_data=bpy.data.cameras.new('Cam'); cam_data.lens=28; cam_data.clip_end=120
cam=bpy.data.objects.new('Cam',cam_data); bpy.context.collection.objects.link(cam); scene.camera=cam
target=bpy.data.objects.new('Target',None); bpy.context.collection.objects.link(target)
con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'

# ---------- animation ----------
def key(obj,frame):
    obj.keyframe_insert('location',frame=frame); obj.keyframe_insert('scale',frame=frame)
for o,t0,t1,mode in ANIM:
    loc0=tuple(o.location); sc0=tuple(o.scale)
    dims=tuple(o.dimensions)
    if t0>2:
        o.scale=(0.001,0.001,0.001); key(o,1); key(o,t0-1)
    if mode=='grow':
        o.scale=(sc0[0],sc0[1],0.001); o.location=(loc0[0],loc0[1],loc0[2]-dims[2]/2)
        key(o,max(1,t0)); o.scale=sc0; o.location=loc0; key(o,t1)
    elif mode=='pop':
        o.scale=(0.001,0.001,0.001); key(o,max(1,t0)); o.scale=(sc0[0]*1.06,sc0[1]*1.06,sc0[2]*1.06); key(o,t1-4 if t1-4>t0 else t1)
        o.scale=sc0; key(o,t1)
    elif mode=='drop':
        o.scale=sc0; o.location=(loc0[0],loc0[1],loc0[2]+2.6); key(o,max(1,t0)); o.location=loc0; key(o,t1)
    o.scale=sc0; o.location=loc0
# smooth interpolation default bezier is fine
# camera path
cam_keys=[(1,(-8.6,-10.2,2.6),(0.3,2.0,2.4)),
          (75,(-8.0,-9.6,3.1),(0.3,2.0,2.9)),
          (150,(-7.4,-9.0,3.9),(0.3,1.9,3.4)),
          (225,(-7.0,-8.7,3.8),(0.3,1.8,3.5)),
          (300,(-7.7,-9.7,4.2),(0.3,1.9,3.6))]
for f,loc,tgt in cam_keys:
    cam.location=loc; cam.keyframe_insert('location',frame=f)
    target.location=tgt; target.keyframe_insert('location',frame=f)
# sun / world dusk transition 225-290
for f,e,col,rot in [(1,3.4,(1,0.95,0.88),52),(200,3.0,(1,0.90,0.78),58),(255,1.1,(1,0.62,0.38),72),(300,0.35,(0.65,0.72,0.95),82)]:
    sun_data.energy=e; sun_data.color=col; sun_data.keyframe_insert('energy',frame=f); sun_data.keyframe_insert('color',frame=f)
    sun.rotation_euler=(math.radians(rot),0,math.radians(-38)); sun.keyframe_insert('rotation_euler',frame=f)
for f,col,strength in [(1,(0.32,0.52,0.78),0.8),(200,(0.38,0.55,0.80),0.75),(260,(0.36,0.46,0.68),0.6),(300,(0.22,0.32,0.55),0.55)]:
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
    bg.inputs[0].keyframe_insert('default_value',frame=f); bg.inputs[1].keyframe_insert('default_value',frame=f)
for lamp,full in [(lamp1,55),(lamp2,55),(lamp3,26),(lamp4,16)]:
    lamp.data.energy=0; lamp.data.keyframe_insert('energy',frame=225)
    lamp.data.energy=full; lamp.data.keyframe_insert('energy',frame=272); lamp.data.keyframe_insert('energy',frame=300)
for mname,full in  [('glass_warm',1.5),('lamp',5.0),('glass',0.55)]:
    bs=M[mname].node_tree.nodes['Principled BSDF']
    inp=bs.inputs.get('Emission Strength')
    if inp:
        inp.default_value=0; inp.keyframe_insert('default_value',frame=225)
        inp.default_value=full; inp.keyframe_insert('default_value',frame=272); inp.keyframe_insert('default_value',frame=300)

scene.frame_set(300)
print('OBJECTS',len(bpy.data.objects),'ANIM',len(ANIM),'ENGINE',scene.render.engine)
if MODE=='still':
    frame=int(argv[1]); out=argv[2]; pct=int(argv[3]) if len(argv)>3 else 50
    scene.frame_set(frame); scene.render.resolution_percentage=pct
    scene.render.filepath=os.path.abspath(out); scene.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True); print('STILL_DONE',out)
elif MODE=='render':
    start,end,outdir=int(argv[1]),int(argv[2]),argv[3]
    os.makedirs(outdir,exist_ok=True)
    scene.frame_start=start; scene.frame_end=end
    scene.render.filepath=os.path.join(os.path.abspath(outdir),'f_')
    scene.render.image_settings.file_format='PNG'
    bpy.ops.render.render(animation=True); print('RENDER_DONE',start,end)
