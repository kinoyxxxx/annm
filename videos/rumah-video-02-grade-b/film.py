world=bpy.data.worlds.new('Langit sesudah hujan');sc.world=world;world.use_nodes=True
nt=world.node_tree;env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(ASSETS/'dusk.hdr'))
tex=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeMapping');mapping.inputs['Rotation'].default_value[2]=2.05;nt.links.new(tex.outputs['Generated'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],env.inputs[0])
bg=nt.nodes.get('Background');nt.links.new(env.outputs[0],bg.inputs[0])
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3;sc.cycles.transparent_max_bounces=6;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.fps=30
sc.view_settings.view_transform='AgX'
camdata=bpy.data.cameras.new('Kamera gang');camera=add('Kamera',camdata);sc.camera=camera
camdata.sensor_fit='VERTICAL';camdata.sensor_height=32;camdata.lens=27.3
camdata.dof.use_dof=False
camdata.clip_start=.025
sc.render.use_motion_blur=False
sc.frame_end=2700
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


# Each row is frame, camera XYZ, point of interest XYZ, focal length in mm.
construction=[
(1,-7.6,-19.2,6.5,0,3.8,.65,22),(115,-6.1,-18.8,9.6,0,4.02,.64,21),
(237,-2.6,-13.8,14.1,-.10,5.38,.94,21),(350,2.10,-12.2,15.4,0,5.46,1.35,21),
(470,5.13,-15.1,11.8,-.16,4.79,2.08,22),(610,3.67,-18.23,6.49,-.24,3.41,2.28,22),
(750,1.46,-18.00,4.13,-.40,2.44,2.09,22)]
tour=[
('carport',751,855,[(2.12,-5.78,1.62,4.84,-.47,1.12,18),(2.78,-4.72,1.49,5.26,-.24,1.01,18)]),
('teras',856,975,[(1.00,-1.69,1.62,-3.37,.39,1.34,17),(.56,-.28,1.55,-3.97,.43,1.38,19)]),
('keluarga',976,1155,[(-1.72,1.75,1.69,-4.79,3.76,1.22,16),(-1.48,2.81,1.53,-4.98,3.92,1.23,17)]),
('makan',1156,1290,[(-1.31,5.12,1.66,-3.40,7.37,1.26,17),(-1.67,5.15,1.54,-3.41,7.36,1.23,18)]),
('dapur',1291,1470,[(-3.41,8.01,1.63,-4.62,10.30,1.41,16),(-3.42,8.30,1.54,-2.08,10.32,1.44,17)]),
('taman-selasar',1471,1620,[(1.32,1.76,1.61,.14,5.20,1.45,18),(1.29,3.04,1.56,.33,6.34,1.40,18)]),
('kamar-utama',1621,1815,[(2.88,1.83,1.64,3.48,4.32,1.31,15),(2.62,1.86,1.49,4.62,4.02,1.18,16)]),
('kamar-belajar',1816,1995,[(2.16,5.40,1.69,4.16,7.39,1.19,15),(2.76,5.19,1.58,3.96,7.47,1.22,15)]),
('kamar-mandi',1996,2190,[(2.24,8.67,1.57,3.46,10.43,1.26,15),(2.71,8.60,1.61,5.01,10.28,1.28,15)]),
('cuci',2191,2340,[(1.36,7.81,1.62,.36,10.43,1.18,17),(1.24,8.36,1.50,.28,10.39,1.11,17)])]
reveal=[(2341,-4.56,-9.82,1.81,-3.10,.01,1.97,19),(2440,-7.14,-12.11,3.31,-1.93,1.18,2.18,19),
(2555,-9.18,-15.91,6.84,-.62,2.02,2.19,22),(2700,-10.33,-18.57,11.74,.66,3.08,1.89,23.2)]
shots=[construction]+[[(start,*coords[0]),(end,*coords[1])] for _,start,end,coords in tour]+[reveal]
def camera_pose(keys,frame):
    x,y,z,ax,ay,az,lens=interpolate(keys,frame)
    camera.location=(x,y,z);camera.rotation_euler=(Vector((ax,ay,az))-camera.location).to_track_quat('-Z','Y').to_euler()
    camdata.lens=lens
sun_data=bpy.data.lights.new('Matahari barat','SUN');sun_data.angle=.13
sun=add('Matahari barat',sun_data);sun.rotation_euler=Vector((.64,.85,-1.14)).to_track_quat('-Z','Y').to_euler()
lights=[(o,o.data.energy) for o in sc.objects if o.type=='LIGHT' and o!=sun]
growth=[(o,start,o.location.z,o.dimensions.z) for o,start,end in items if o.name.startswith(('Kolom','Pasangan ','Poer','Tiang teras','Kaki kanopi'))]
def phase(frame):
    age=interpolate([(1,1),(66,16),(149,38),(257,60),(370,93),(471,114),(540,140),(632,165),(731,190),(2700,198)],frame)[0]
    for o,start,end in items:o.hide_render=not start<=age<end
    for o,start,z,h in growth:
        u=max(.001,smooth(start,start+4,age));o.scale.z=u;o.location.z=z-(1-u)*h/2
    dusk=smooth(2315,2645,frame)
    bg.inputs['Strength'].default_value=.84-.57*dusk
    sky_bg.inputs['Strength'].default_value=.99-.49*dusk
    ramp.color_ramp.elements[0].color=(.82+.17*dusk,.76-.25*dusk,.67-.35*dusk,1)
    warm.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.75+2.70*dusk
    sun_data.energy=1.42-1.28*dusk;sun_data.color=(1,.86-.23*dusk,.68-.27*dusk)
    for o,w in lights:
        if o.name.startswith(('Sconce','Grazing','Aksen tanaman')):intensity=.11+.89*smooth(2340,2520,frame)
        else:intensity=.74+.26*dusk
        o.data.energy=w*intensity
    sc.view_settings.exposure=.26
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.055
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=99
sc.render.use_persistent_data=True
import subprocess
chunk,samples,percent,out=sys.argv[sys.argv.index('--')+1:]
sc.cycles.samples=int(samples);sc.render.resolution_percentage=int(percent)
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
def render_pose(keys,f,path):
    camera_pose(keys,f);sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
def render(f):
    index=max(i for i,shot in enumerate(shots) if f>=shot[0][0])
    keys=shots[index];path=out/f'f{f:04d}.jpg'
    phase(f);sc.frame_set(f)
    # Short dissolves retain original sharp pixels on either side of each edit.
    if index and f-keys[0][0]<6:
        old=out/'old.jpg';new=out/'new.jpg'
        render_pose(shots[index-1],f,old);render_pose(keys,f,new)
        alpha=smooth(-1,6,f-keys[0][0])
        script="from PIL import Image;import sys;a,b,c,t=sys.argv[1:];Image.blend(Image.open(a),Image.open(b),float(t)).save(c,quality=99,subsampling=0)"
        subprocess.run(['/usr/bin/python3','-c',script,str(old),str(new),str(path),str(alpha)],check=True)
        old.unlink();new.unlink()
    else:render_pose(keys,f,path)
times={}
for section in chunk.split(','):
    a,*rest=map(int,section.split('-'));b=rest[0] if rest else a
    assert 1<=a<=b<=2700
    for f in range(a,b+1):
        start=time.monotonic();render(f);times[f]=round(time.monotonic()-start,3)
        (out/'timings.json').write_text(json.dumps(dict(blender=bpy.app.version_string,engine=sc.render.engine,samples=int(samples),percent=int(percent),seconds=times)))
