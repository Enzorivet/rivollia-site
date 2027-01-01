# Films à 60 images par seconde. Entre deux images clés, chaque pixel est repris au bon endroit grâce à la géométrie exacte de la scène.
import sys
exec(open('film.py').read());exec(open('geo.py').read());geometrie()
oi=t.nodes.new('ShaderNodeObjectInfo');mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=6000;co3=t.nodes.new('ShaderNodeCombineXYZ');ad2=t.nodes.new('ShaderNodeVectorMath');ad2.operation='ADD'
t.links.new(oi.outputs['Object Index'],mu.inputs[0]);t.links.new(mu.outputs[0],co3.inputs[2]);t.links.new(ad.outputs[0],ad2.inputs[0]);t.links.new(co3.outputs[0],ad2.inputs[1]);t.links.new(ad2.outputs[0],em.inputs['Color'])
def etat(W,H,d=-1):
    """Positions, numéro du battant, caméra, et matrice de chaque battant."""
    p=positions(W,H);n=np.zeros(p.shape[:2],np.uint8)
    with np.errstate(invalid='ignore'):
        n=np.where(p[...,2]>2900,np.floor((p[...,2]+3000)/6000),0).astype(np.uint8)
    p[...,2]-=n*6000.
    bat=[np.array(o.matrix_world,np.float64) for e,s,o in portes if e==d]
    return dict(p=p,n=n,P=camera(W,H),C=np.array(S.camera.matrix_world,np.float64),bat=bat,W=W,H=H)
def vers(e,k):
    """Où se trouvent les points de l'état e dans l'image clé k, et à quel point on les y voit."""
    W,H=e['W'],e['H'];X=e['p'].copy();ciel=np.isnan(X[...,0])
    if ciel.any():
        y,x=np.nonzero(ciel);inv=np.linalg.inv(e['P']);v=np.stack([(x+.5)/W*2-1,1-(y+.5)/H*2,np.ones(len(x)),np.ones(len(x))]);q=inv@v;q=(q[:3]/q[3]).T-e['C'][:3,3];q/=np.linalg.norm(q,axis=1)[:,None];X[ciel]=k['C'][:3,3]+q*1e5
    for j,(a,b) in enumerate(zip(e['bat'],k['bat'])):
        z=e['n']==j+1
        if z.any():M=b@np.linalg.inv(a);X[z]=X[z]@M[:3,:3].T+M[:3,3]
    P=k['P'].astype(np.float32);q=X@P[:,:3].T+P[:,3];w=q[...,3];ok=w>.05;w=np.where(ok,w,1)
    u=((q[...,0]/w+1)/2*W-.5).astype(np.float32);v=((1-q[...,1]/w)/2*H-.5).astype(np.float32)
    ok&=(u>-.6)&(u<W-.4)&(v>-.6)&(v<H-.4)
    net=np.zeros((H,W),np.float32)
    for q,(du,dv) in enumerate(((0,0),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))):
        r=cv2.remap(k['p'],u+du,v+dv,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);dist=np.linalg.norm(r-X,axis=2)
        bon=np.where(ciel,np.isnan(r[...,0]),np.nan_to_num(dist,nan=1e9)<.04+.01*w);net+=bon*(.2 if q==0 else .2)
    vu=np.where(net>.99,1,np.maximum(net,.01)**3*.12) # un pixel entouré de sa propre matière compte bien plus qu'un pixel de bord
    return u,v,ok,vu,w
def melange(e,A,B,f):
    if f<1e-4:return A['im'].copy()
    if f>1-1e-4:return B['im'].copy()
    r=[]
    for k,poids in ((A,1-f),(B,f)):
        u,v,ok,vu,w=vers(e,k);im=cv2.remap(k['im'],u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        r.append((im,cv2.GaussianBlur(np.where(ok,vu,1e-6).astype(np.float32),(3,3),.5)*poids))
    s=r[0][1]+r[1][1]+1e-12;return np.clip((r[0][0]*r[0][1][...,None]+r[1][0]*r[1][1][...,None])/s[...,None],0,255)
def film(v,sortie,cles,pose,d,n,courbe,seules=None):
    """cles : [(instant, image)] ; n : nombre d'images du film ; courbe : avancement -> instant."""
    W,H=V[v]['t'];K=[]
    for j,(e,s,o) in enumerate(portes):o.pass_index=0
    for j,o in enumerate([o for e,s,o in portes if e==d]):o.pass_index=j+1
    for tt,f in cles:
        pose(tt);k=etat(W,H,d);k['im']=cv2.imread(f).astype(np.float32);k['t']=tt;K.append(k)
    os.makedirs(sortie,exist_ok=True)
    for i in (seules or range(n)):
        g=f'{sortie}/{i:03d}.png'
        if os.path.exists(g):continue
        tt=courbe(i/(n-1));j=max(0,min(len(K)-2,sum(k['t']<=tt+1e-9 for k in K)-1));A,B=K[j],K[j+1];pose(tt)
        im=melange(etat(W,H,d),A,B,(tt-A['t'])/(B['t']-A['t']));cv2.imwrite(g,im.astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
    print('FILM',sortie,flush=True)
KA=lambda v:[(i/27,f'im/{v}a{i:02d}.png') for i in list(range(0,27,2))+[27]]
KD=lambda v,d:[(0,f'im/{v}a27.png')]+[((i+1)/12,f'im/{v}{d}{i:02d}.png') for i in range(1,12,2)]
if __name__=='__main__' and len(sys.argv)>1:
    q=sys.argv[1]
    if q=='essai':
        t0=time.time();film('l','film/e',KA('l'),lambda x:approche('l',x),-1,300,lambda x:x,[144]);print(time.time()-t0)
    for v in 'lp':
        if q==v+'a':film(v,f'film/{v}a',KA(v),lambda x:approche(v,x),-1,150,lambda x:x)
        if q==v+'d':
            for d in range(2):film(v,f'film/{v}{d}',KD(v,d),lambda x:entree(v,d,x),d,48,lambda x:x)
