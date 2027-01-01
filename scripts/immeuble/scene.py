import bpy,math,random,sys,os
import numpy as np
from mathutils import Vector,Matrix
random.seed(7);rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;C=bpy.context.collection
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,trans=0,em=0,emc=None,ior=1.45,bump=0,scale=30,var=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior
    if em:b.inputs['Emission Color'].default_value=(*(emc or col),1);b.inputs['Emission Strength'].default_value=em
    if bump or var:
        g=t.nodes.new('ShaderNodeTexCoord');z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=8;t.links.new(g.outputs['Object'],z.inputs['Vector'])
        if bump:
            u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;t.links.new(z.outputs['Fac'],u.inputs['Height']);t.links.new(u.outputs['Normal'],b.inputs['Normal'])
        if var:
            r=t.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=1-var;r.inputs['To Max'].default_value=1+var;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Color'].default_value=(*col,1)
            z2=t.nodes.new('ShaderNodeTexNoise');z2.inputs['Scale'].default_value=scale/40;z2.inputs['Detail'].default_value=6;t.links.new(g.outputs['Object'],z2.inputs['Vector']);t.links.new(z2.outputs['Fac'],r.inputs['Value']);t.links.new(r.outputs['Result'],h.inputs['Value']);t.links.new(h.outputs['Color'],b.inputs['Base Color'])
    return m
BLANC=mat('beton',(.72,.69,.64),.55,bump=.12,scale=14,var=.07)
OR=mat('laiton',(.62,.40,.15),.24,1,bump=.04,scale=60)
ORS=mat('laitonsombre',(.36,.23,.09),.34,1)
VERRE=mat('verre',(.93,.97,.98),.015,0,1,ior=1.45)
INT=mat('interieur',(.78,.70,.60),.8)
BOIS=mat('bois',(.36,.21,.11),.5,bump=.1,scale=8,var=.2)
RIDEAU=mat('rideau',(.86,.83,.78),.9)
LUM=mat('lumiere',(1,.80,.56),.5,em=5,emc=(1,.74,.46))
LED=mat('led',(1,.84,.6),.5,em=7,emc=(1,.78,.5))
CLARTE=mat('clarte',(1,1,1),.5,em=5,emc=(1,.95,.88))
EAU=mat('eau',(.02,.045,.05),.03,0,bump=.10,scale=2.2)
FEUILLE=mat('feuille',(.115,.16,.06),.6,var=.35,scale=60);FEUILLE.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0
TRONC=mat('tronc',(.16,.11,.08),.9,bump=.6,scale=10)
def me(n,v,f,m,smooth=False):
    d=bpy.data.meshes.new(n);d.from_pydata([tuple(map(float,x)) for x in v],[],f);d.materials.append(m)
    if smooth:d.shade_smooth()
    d.update();o=bpy.data.objects.new(n,d);C.objects.link(o);return o
class Lot:
    def __init__(s):s.v=[];s.f=[]
    def box(s,c,d,r=0):
        n=len(s.v);ca,sa=math.cos(r),math.sin(r)
        for z in(-.5,.5):
            for x,y in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
                a,b=x*d[0],y*d[1];s.v.append((c[0]+a*ca-b*sa,c[1]+a*sa+b*ca,c[2]+z*d[2]))
        s.f+=[(n,n+3,n+2,n+1),(n+4,n+5,n+6,n+7)]+[(n+i,n+(i+1)%4,n+4+(i+1)%4,n+4+i) for i in range(4)]
    def go(s,n,m):return me(n,s.v,s.f,m)
# --- corps : dalles ondulantes
N=360;Z0=8.6;HE=3.45;NE=8
def contour(k,off=0):
    th=np.linspace(0,2*np.pi,N,endpoint=False);e=2/2.9
    a=17.2-.25*k;b=8.6
    x=a*np.sign(np.cos(th))*np.abs(np.cos(th))**e;y=b*np.sign(np.sin(th))*np.abs(np.sin(th))**e
    w=1.55*np.sin(2.0*th+.62*k)+.8*np.sin(3*th-.45*k+1)
    P=np.stack([x,y],1);T=np.roll(P,-1,0)-np.roll(P,1,0);nn=np.stack([T[:,1],-T[:,0]],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    P=P+nn*(w[:,None]+off)
    for _ in range(3):P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    P[:,1]+=9.2;return P,nn
def loft(n,k,prof,m,ferme=True):
    v=[];f=[]
    for o,z in prof:
        P,_=contour(k,o);v+=[(p[0],p[1],z) for p in P]
    L=len(prof)
    for j in range(L-1):
        for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    if ferme:f.append(tuple(range(N))[::-1]);f.append(tuple(range((L-1)*N,L*N)))
    return me(n,v,f,m,False if not ferme else False)
fins=Lot();mont=Lot();cloi=Lot();rid=Lot();noy=Lot();plaf=Lot()
for k in range(NE+1):
    z=Z0+k*HE;e=.62
    pr=[(-.5,z-.28),(-.12,z-.22),(0,z-.08),(.03,z+.08),(0,z+.24),(-.08,z+.32),(-.2,z+.34)]
    o=loft(f'dalle{k}',k,pr,BLANC)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    # filet d'or sous la rive
    loft(f'filet{k}',k,[(-.28,z-.33),(-.24,z-.33),(-.24,z-.26),(-.28,z-.26)],OR,False)
    if k==NE:break
    zb,zt=z+.34,z+HE-.28
    loft(f'vitrage{k}',k+.5,[(-2.35,zb),(-2.35,zt)],VERRE,False)
    loft(f'garde{k}',k,[(-.16,zb),(-.16,zb+1.02),(-.18,zb+1.02),(-.18,zb)],VERRE,False)
    P,nn=contour(k,-.17)
    for i in range(0,N,1):
        a=P[i];b=P[(i+1)%N];d=b-a;mont.box(((a[0]+b[0])/2,(a[1]+b[1])/2,zb+1.04),(np.linalg.norm(d)+.02,.045,.035),math.atan2(d[1],d[0]))
    P,nn=contour(k,-.62);Pg,ng=contour(k+.5,-2.35);acc=0
    pas=.0
    seg=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);s=np.concatenate([[0],np.cumsum(seg)]);tot=s[-1];u=0
    while u<tot:
        i=min(int(np.searchsorted(s,u))%N,N-1);dens=math.sin(u/tot*2*math.pi*3+k*.8)
        if dens>-.15:fins.box((P[i][0],P[i][1],(zb+zt)/2),(.055,.42,zt-zb),math.atan2(nn[i][1],nn[i][0])+math.pi/2+.5*dens)
        u+=.42 if dens>.5 else .62
    sg=np.linalg.norm(np.roll(Pg,-1,0)-Pg,axis=1);sc=np.cumsum(sg);u=0
    while u<sc[-1]:
        i=int(np.searchsorted(sc,u))%N;ang=math.atan2(ng[i][1],ng[i][0]);mont.box((Pg[i][0],Pg[i][1],(zb+zt)/2),(.06,.12,zt-zb),ang+math.pi/2)
        if rng.random()<.42:
            for q in range(int(rng.integers(5,14))):
                j=(i+q//3)%N;p=Pg[j]-ng[j]*(.35+.05*(q%2))+(Pg[(j+1)%N]-Pg[j])*(q%3)/3;rid.box((p[0],p[1],(zb+zt)/2),(.12,.05,zt-zb),math.atan2(ng[j][1],ng[j][0])+math.pi/2+(.5 if q%2 else -.5))
        if rng.random()<.22:
            p=Pg[i]-ng[i]*3;cloi.box((p[0],p[1],(zb+zt)/2),(.12,5.4,zt-zb),ang+math.pi/2)
        u+=1.9
    noy.box((0,9.2,(zb+zt)/2),(20-.4*k,6.4,zt-zb))
    for x in np.arange(-13,13.1,2.6):
        for y in(3.4,15):
            if rng.random()<.62:plaf.box((x,y,zt-.03),(1.5,.5,.04))
fins.go('lames',OR);mont.go('montants',ORS);cloi.go('cloisons',INT);rid.go('rideaux',RIDEAU);noy.go('noyau',BOIS);plaf.go('plafonniers',LUM)
# --- socle à trois portes
PX=(-8.2,0,8.2);LP=2.15;HP=5.9;PROF=2.4
def arche(x,l,h,n=40):
    r=l;pts=[(x-l,-.6),(x-l,h-r)]
    pts+=[(x-l*math.cos(t),h-r+r*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]
    return pts+[(x+l,h-r),(x+l,-.6)]
def plaque(n,ext,trous,prof,y,m,bev=.05):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=prof/2;c.bevel_depth=bev;c.bevel_resolution=3
    for pts in[ext]+trous:
        s=c.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
        for p,q in zip(s.points,pts):p.co=(q[0],q[1],0,1)
    c.materials.append(m);o=bpy.data.objects.new(n,c);C.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(0,y,0);return o
W=17.5;T=8.3
def pierre_mur():
    m=mat('travertin',(.70,.655,.585),.5,bump=.18,scale=9);t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');k=t.nodes.new('ShaderNodeTexBrick');k.offset=.5
    for a,v in(('Scale',1),('Mortar Size',.009),('Brick Width',2.9),('Row Height',.92),('Mortar Smooth',.1),('Bias',0)):k.inputs[a].default_value=v
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.62;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,7,1);t.links.new(g.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector'])
    k.inputs['Color1'].default_value=(.74,.69,.61,1);k.inputs['Color2'].default_value=(.66,.61,.535,1);k.inputs['Mortar'].default_value=(.30,.27,.23,1);t.links.new(g.outputs['Object'],k.inputs['Vector'])
    h=t.nodes.new('ShaderNodeHueSaturation');q=t.nodes.new('ShaderNodeMapRange');q.inputs['From Min'].default_value=.3;q.inputs['From Max'].default_value=.7;q.inputs['To Min'].default_value=.80;q.inputs['To Max'].default_value=1.12
    t.links.new(n.outputs['Fac'],q.inputs['Value']);t.links.new(q.outputs['Result'],h.inputs['Value']);t.links.new(k.outputs['Color'],h.inputs['Color']);t.links.new(h.outputs['Color'],b.inputs['Base Color']);return m
PIERRE=pierre_mur()
plaque('mur',[(-W,-1),(W,-1),(W,T),(-W,T)],[[(a,b) if b>0 else (a,-.4) for a,b in arche(x,LP,HP)] for x in PX],PROF,PROF/2,PIERRE,.06)
so=Lot();so.box((0,11,4.1),(35,15.4,8.2));
# les vestibules sont creusés : le corps du socle est fait de murs
so=Lot()
for x in(-W+.3,W-.3):so.box((x,10,4),(.6,17,8.4))
so.box((0,18.4,4),(35,.6,8.4));so.box((0,10,8.25),(35,17,.5));so.go('socle',BLANC)
vest=Lot();sol=Lot();tr=Lot();lp=Lot();fond=Lot()
portes=[]
for d,x in enumerate(PX):
    for s in(-1,1):vest.box((x+s*(LP+.45),PROF+5,3.4),(.5,10,7.2))
    vest.box((x,PROF+5,6.75),(2*LP+1.4,10,.4));sol.box((x,PROF+4.2,.0),(2*LP+.6,13,.06))
    fond.box((x,PROF+9.8,3.2),(2*LP+.6,.1,6.8))
    for y in np.arange(PROF+1.2,PROF+9,1.7):lp.box((x,y,6.52),(3.4,.09,.05))
    for y in np.arange(PROF+1.2,PROF+9,1.7):
        for s in(-1,1):lp.box((x+s*(LP+.18),y,3.3),(.05,.09,6.4))
    # encadrement d'or et trait de lumière
    pts=arche(x,LP,HP)
    ext=arche(x,LP+.02,HP+.02);inn=arche(x,LP-.10,HP-.10)
    plaque(f'cadre{d}',[(a,max(b,0)) for a,b in ext]+[(a,max(b,0)) for a,b in inn[::-1]],[],PROF+.24,PROF/2,OR,.01)
    e2=arche(x,LP+.26,HP+.26);i2=arche(x,LP+.20,HP+.20)
    plaque(f'led{d}',[(a,max(b,0)) for a,b in e2]+[(a,max(b,0)) for a,b in i2[::-1]],[],.05,-.055,LED,.0)
    # deux vantaux nervurés
    for s in(-1,1):
        L=LP-.12;v=[]
        haut=lambda u:(HP-.12-LP+.02)+math.sqrt(max((LP-.12)**2-(u)**2,0))
        l=Lot();n=17
        for i in range(n):
            u=(i+.5)/n*L; # distance au centre
            h=haut(min(u+L/n/2,L*.999));l.box((s*u-s*L,0,h/2+.03),(L/n*.70,.16,h-.06));l.box((s*u-s*L,.02,h/2+.03),(L/n+.002,.07,h-.06))
        o=l.go(f'vantail{d}{s}',OR);o.location=(x+s*L,.95,0);portes.append((d,s,o))
        q=Lot();q.box((-s*L+s*.17,-.17,1.75),(.05,.07,2.3));p=q.go('poignee',ORS);p.parent=o
vest.go('vest',INT);sol.go('sol',BOIS);lp.go('lignes',LED);fond.go('fond',CLARTE)
def texte(t,x,z,taille,y=-.09,ep=.035,m=OR,esp=1.25):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=F;c.size=taille;c.extrude=ep;c.align_x='CENTER';c.space_character=esp;c.bevel_depth=.004;c.materials.append(m)
    o=bpy.data.objects.new(t,c);C.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);return o
F=bpy.data.fonts.load(os.path.abspath('m.ttf'))
for t,x in zip(('ACHETER','LOUER','INVESTIR'),PX):texte(t,x,6.68,.86,m=ORS)
texte('RIVOLLIA',0,Z0+.38,1.5,y=-1.1,ep=.09,esp=1.5).name='enseigne'
# --- parvis
def dallage():
    m=bpy.data.materials.new('pierre');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');k=t.nodes.new('ShaderNodeTexBrick');k.offset=.5
    for a,v in(('Scale',1),('Mortar Size',.012),('Brick Width',2.4),('Row Height',1.2),('Mortar Smooth',.2)):k.inputs[a].default_value=v
    k.inputs['Color1'].default_value=(.36,.33,.29,1);k.inputs['Color2'].default_value=(.43,.40,.355,1);k.inputs['Mortar'].default_value=(.11,.10,.09,1)
    z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=.35;z.inputs['Detail'].default_value=8;r=t.nodes.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.65;r.inputs['To Min'].default_value=.10;r.inputs['To Max'].default_value=.36
    for q in(k,z):t.links.new(g.outputs['Object'],q.inputs['Vector'])
    t.links.new(z.outputs['Fac'],r.inputs['Value']);t.links.new(r.outputs['Result'],b.inputs['Roughness']);t.links.new(k.outputs['Color'],b.inputs['Base Color']);return m
me('parvis',[(-27.5,-200,0),(27.5,-200,0),(27.5,4,0),(-27.5,4,0)],[(0,1,2,3)],dallage())
HERBE=mat('herbe',(.075,.115,.032),.95,bump=1,scale=55,var=.4);HERBE.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1
me('pelouse',[(-700,-200,-.04),(700,-200,-.04),(700,420,-.04),(-700,420,-.04)],[(0,1,2,3)],HERBE)
def brins():
    n=60000;X=rng.uniform(27.6,75,n)*rng.choice((-1,1),n);Y=rng.uniform(-45,30,n);v=[];f=[]
    for x,y in zip(X,Y):
        a=rng.uniform(0,6.28);h=rng.uniform(.10,.24);w=.022;q=len(v);v+=[(x-w*math.cos(a),y-w*math.sin(a),-.04),(x+w*math.cos(a),y+w*math.sin(a),-.04),(x+rng.normal(0,.05),y+rng.normal(0,.05),h)];f.append((q,q+1,q+2))
    me('brins',v,f,HERBE)
brins()
def haie(x0,x1,y0,y1,h):
    n=int((x1-x0+.5)*(y1-y0+.5)*h*170);v=[];f=[]
    for _ in range(n):
        p=np.array((rng.uniform(x0,x1),rng.uniform(y0,y1),rng.uniform(0,h)));k=rng.integers(0,3)
        if k==0:p[0]=rng.choice((x0,x1))
        elif k==1:p[1]=rng.choice((y0,y1))
        else:p[2]=h
        p+=rng.normal(0,.05,3);a=rng.normal(0,1,3);a/=np.linalg.norm(a);b=np.cross(a,rng.normal(0,1,3));b/=np.linalg.norm(b);l=rng.uniform(.05,.09);q=len(v);v+=[p-a*l,p+b*l*.6,p+a*l,p-b*l*.6];f.append((q,q+1,q+2,q+3))
    me('haie',v,f,FEUILLE);z=Lot();z.box(((x0+x1)/2,(y0+y1)/2,h/2),(x1-x0-.1,y1-y0-.1,h-.1));z.go('coeur',mat('ombre',(.012,.018,.006),1))
for s in(-1,1):
    a,b=sorted((s*17.9,s*27.3));haie(a,b,.6,1.9,1.15)
bas=Lot();eau=Lot()
for s in(-1,1):
    x=s*19;eau.box((x,-17,.07),(14,22,.1))
    for cx,cy,dx,dy in((x-7.15,-17,.3,22.6),(x+7.15,-17,.3,22.6),(x,-28.16,13.98,.28),(x,-5.84,13.98,.28)):bas.box((cx,cy,.12),(dx,dy,.24))
bas.go('margelles',BLANC);eau.go('eau',EAU)
# --- arbres
def arbre(n,H,R,seed):
    r=np.random.default_rng(seed);v=[];f=[];tv=[];tf=[]
    def tube(a,b,ra,rb):
        a,b=np.array(a),np.array(b);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,(0,1,.1));u/=np.linalg.norm(u);w=np.cross(d,u);q=len(tv)
        for p,rr in((a,ra),(b,rb)):
            for t in np.linspace(0,2*np.pi,8,endpoint=False):tv.append(p+rr*(math.cos(t)*u+math.sin(t)*w))
        for i in range(8):tf.append((q+i,q+(i+1)%8,q+8+(i+1)%8,q+8+i))
    h=H*.36;tube((0,0,0),(0.1,0,h),.17,.12);am=[]
    for i in range(26):
        th=r.uniform(0,2*np.pi);ph=r.uniform(-.25,1);c=np.array((R*.72*math.cos(th)*math.sqrt(1-ph*ph*.8),R*.72*math.sin(th)*math.sqrt(1-ph*ph*.8),h+H*.30+ph*H*.27));am.append(c);tube((.1,0,h*.95),c,.07,.015)
    for c in am:
        for _ in range(620):
            p=c+np.clip(r.normal(0,1,3),-1.7,1.7)*np.array((R*.21,R*.21,R*.17));a=r.normal(0,1,3);a/=np.linalg.norm(a);b=np.cross(a,r.normal(0,1,3));b/=np.linalg.norm(b);l=r.uniform(.07,.13);q=len(v);v+=[p-a*l,p+b*l*.42,p+a*l,p-b*l*.42];f.append((q,q+1,q+2,q+3))
    a=me(n,v,f,FEUILLE);b=me(n+'t',tv,tf,TRONC);b.parent=a;return a,b
mod=[arbre(f'arbre{i}',7.5+i,2.5+.25*i,i) for i in range(3)]
def planter(i,x,y,s,rz):
    for o in mod[i]:
        d=bpy.data.objects.new('p',o.data);C.objects.link(d);d.location=(x,y,0);d.scale=(s,)*3;d.rotation_euler=(0,0,rz)
for i,(x,y,s) in enumerate([(-29,-22,1),(-29,-14,1.1),(-29,-6,1),(29,-22,1.05),(29,-14,.95),(29,-6,1.1),(-24,6,1.3),(24,6,1.25),(-34,10,1.5),(35,12,1.6),(-44,0,1.4),(45,2,1.4),(-52,22,1.8),(54,24,1.8),(-40,28,1.7),(40,30,1.9),(-26,34,1.8),(25,36,1.9),(-66,12,1.7),(68,14,1.7)]):planter(i%3,x,y,s,i*1.3)
for a,b in mod:a.location=(0,300,-50)
# --- collines
NX,NY=640,210
gx=np.linspace(-800,800,NX);gy=130+770*np.linspace(0,1,NY)**1.5;X,Y=np.meshgrid(gx,gy)
bz=sum(a*np.sin(X*q+p+np.sin(Y*q*.7)*1.3)*np.cos(Y*q*.8+p*2) for a,q,p in((30,.006,1),(17,.0135,2.3),(9,.031,.7),(5,.066,4),(2.6,.13,1.9)))
dd=(Y-130)/770;crete=1-np.abs(np.sin(X*.011+Y*.006+.6))**.8
Z=-3+(190*dd**.8+bz*np.minimum(1,dd*3)+34*crete*np.minimum(1,dd*2.2))*(.5+.5*np.minimum(1,np.abs(X+80)/380))
Z+=rng.uniform(0,1,Z.shape)**2*6.5*np.minimum(1,.35+dd*2)
v=np.stack([X,Y,Z],-1).reshape(-1,3);f=[(q*NX+p,q*NX+p+1,(q+1)*NX+p+1,(q+1)*NX+p) for q in range(NY-1) for p in range(NX-1)]
def coll():
    m=mat('collines',(.062,.092,.030),1,var=.55,scale=1.6);t=m.node_tree;b=t.nodes['Principled BSDF'];out=t.nodes['Material Output'];cd=t.nodes.new('ShaderNodeCameraData');r=t.nodes.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=120;r.inputs['From Max'].default_value=950;r.inputs['To Min'].default_value=.10;r.inputs['To Max'].default_value=.60
    e=t.nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=(.62,.72,.84,1);e.inputs['Strength'].default_value=.62;x=t.nodes.new('ShaderNodeMixShader');t.links.new(cd.outputs['View Z Depth'],r.inputs['Value']);t.links.new(r.outputs['Result'],x.inputs[0]);t.links.new(b.outputs[0],x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],out.inputs[0]);return m
me('collines',v,f,coll(),False)
# --- ciel et soleil
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;sky=t.nodes.new('ShaderNodeTexSky')
print([e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items])
sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(17);sky.sun_rotation=math.radians(222);sky.sun_disc=False
for a,v in(('aerosol_density',1.6),('air_density',1.0),('altitude',300)):
    if hasattr(sky,a):setattr(sky,a,v)
bg=t.nodes['Background'];t.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.12
L=bpy.data.lights.new('soleil','SUN');L.energy=5.2;L.angle=math.radians(.9);L.color=(1,.79,.56);o=bpy.data.objects.new('soleil',L);C.objects.link(o)
d=Vector((.86,.60,-.40));o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# --- caméra
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;cam.clip_end=3000
def vise(p,q,mm=30,sx=0,sy=0):
    co.location=p;co.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=mm;cam.shift_x=sx;cam.shift_y=sy
def ouvre(d,a):
    for e,s,o in portes:o.rotation_euler[2]=(-s*a if e==d else 0)
r=S.render;r.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.07
S.cycles.max_bounces=7;S.cycles.transmission_bounces=6;S.cycles.transparent_max_bounces=6;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=4;r.use_persistent_data=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25
def rendre(f,w,h,n=48):
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;S.cycles.samples=n;r.image_settings.file_format='PNG';r.filepath=os.path.abspath(f);bpy.ops.render.render(write_still=True)
