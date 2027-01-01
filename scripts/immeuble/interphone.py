# L'interphone de la page Contact et de l'accueil : une platine en laiton sur le mur de pierre. Une image au repos, une par bouton allumé.
import bpy,math,os,sys
S=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=bpy.context.collection
def mat(n,col,r=.5,me=0,em=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me
    if em:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=em
    return m
def brosse(n,col,r):
    m=mat(n,col,r,1);t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(900,900,6);z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1;z.inputs['Detail'].default_value=3
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.10;u.inputs['Distance'].default_value=.0004;t.links.new(g.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],z.inputs['Vector']);t.links.new(z.outputs['Fac'],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
def pierre():
    m=mat('pierre',(.7,.67,.62),.55);t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.2,2.2,16);z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.4;z.inputs['Detail'].default_value=10;z.inputs['Distortion'].default_value=.6
    r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[0].color=(.50,.46,.40,1);r.color_ramp.elements[1].position=.66;r.color_ramp.elements[1].color=(.76,.73,.68,1)
    z2=t.nodes.new('ShaderNodeTexNoise');z2.inputs['Scale'].default_value=160;z2.inputs['Detail'].default_value=6;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.22;u.inputs['Distance'].default_value=.0012
    t.links.new(g.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],z.inputs['Vector']);t.links.new(z.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);t.links.new(g.outputs['Object'],z2.inputs['Vector']);t.links.new(z2.outputs['Fac'],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
OR=brosse('laiton',(.86,.56,.24),.24);SOMBRE=mat('sombre',(.35,.22,.08),.3,1);NOIR=mat('noir',(.006,.007,.009),.08);MAT=mat('creux',(.01,.01,.01),.7);PIERRE=pierre()
def ajoute(o,m,biseau=0,seg=4):
    o.data.materials.clear();o.data.materials.append(m)
    if biseau:q=o.modifiers.new('b','BEVEL');q.width=biseau;q.segments=seg;q.limit_method='ANGLE'
    if o.type=='MESH':
        for f in o.data.polygons:f.use_smooth=True
        q=o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def boite(x,y,z,dx,dy,dz,m,b=.0015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(dx,dy,dz);bpy.ops.object.transform_apply(location=False,rotation=False);return ajoute(o,m,b)
def rond(x,y,z,r,e,m,b=.0008):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=e,vertices=96,location=(x,y,z),rotation=(math.pi/2,0,0));return ajoute(bpy.context.object,m,b)
def anneau(x,y,z,R,r,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=128,minor_segments=24,location=(x,y,z),rotation=(math.pi/2,0,0));return ajoute(bpy.context.object,m)
F=bpy.data.fonts.load(os.path.abspath('m.ttf'))
def texte(t,x,z,h,y,m,al='LEFT',esp=1.2,ep=.0004):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=F;c.size=h;c.extrude=ep;c.align_x=al;c.align_y='CENTER';c.space_character=esp;c.materials.append(m);o=bpy.data.objects.new(t,c);C.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);return o
# mur en grandes dalles, joints fins
for i in range(-3,4):
    for j in range(-3,4):boite(i*.62+.31+(j%2)*.15,.05,j*.31+.155,.617,.1,.307,PIERRE,.0012)
boite(0,.06,0,6,.114,4,mat('joint',(.50,.47,.42),.8),0) # fond des joints, sinon ils sont noirs
# platine
L,H=.170,.400;boite(0,-.006,0,L,.012,H,OR,.0028).name='platine'
for x in(-1,1):
    for z in(-1,1):rond(x*(L/2-.011),-.0125,z*(H/2-.011),.0032,.002,SOMBRE,.0004)
# œil de la caméra, haut-parleur
rond(-.045,-.0125,.150,.019,.003,SOMBRE);rond(-.045,-.0145,.150,.0155,.003,NOIR)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.011,segments=64,ring_count=32,location=(-.045,-.013,.150));ajoute(bpy.context.object,NOIR)
for k in range(5):boite(.028,-.0121,.166-k*.008,.072,.0012,.0028,MAT,.0006)
# écran : le texte vient du site
boite(0,-.0125,.075,.138,.003,.066,SOMBRE,.0012);boite(0,-.0135,.075,.132,.003,.060,NOIR,.0010)
# boutons
Y=[-.030,-.110];LED=[]
for z,t in zip(Y,('ACHETER','LOUER')):
    a=anneau(-.045,-.0125,z,.0215,.0016,mat('anneau'+t,(1,.80,.50),.4));b=rond(-.045,-.0145,z,.0185,.008,OR,.0016);LED.append((a,b));b.name='bouton'
    texte(t,-.012,z,.0118,-.0122,NOIR)
# lumières : fin d'après-midi rasante, grand ciel doux
def aire(p,q,s,e,col):
    from mathutils import Vector
    l=bpy.data.lights.new('a','AREA');l.size=s;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
aire((-1.5,-.9,1.1),(0,0,0),.28,34,(1,.80,.58));aire((1.3,-1.8,.6),(0,0,0),1.8,17,(.80,.88,1));aire((0,-1.6,-1.3),(0,0,0),1.2,6,(1,.92,.82))
aire((-.55,-2.4,.55),(0,0,.05),.5,9,(1,.90,.76));aire((.75,-2.2,-.5),(0,0,-.05),.35,4,(1,.84,.66))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.76,1);w.node_tree.nodes['Background'].inputs[1].default_value=.28
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;co.location=(0,-2.2,0);co.rotation_euler=(math.pi/2,0,0);cam.lens=100;cam.sensor_fit='VERTICAL';cam.sensor_height=24
r=S.render;r.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.15
k=float(sys.argv[1]) if len(sys.argv)>1 else 1
r.resolution_x=int(1200*k);r.resolution_y=int(1440*k);S.cycles.samples=int(96*k)
for n in ([-1,0,1] if k==1 else [1]):
    for i,(a,b) in enumerate(LED):
        q=a.data.materials[0].node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(1,.74,.38,1);q.inputs['Emission Strength'].default_value=9 if i==n else .0;b.location.y=-.0125 if i==n else -.0145
    f=f"im/{'sonnette' if k==1 else 'essai'}{n+1}.png";r.filepath=os.path.abspath(f);bpy.ops.render.render(write_still=True);print(f,flush=True)
