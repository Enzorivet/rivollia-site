exec(open('scene.py').read())
import time
lis=lambda t:t*t*(3-2*t)
mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
V={'l':dict(t=(1440,810),A=((-17,-60,3.6),(-8.5,0,15.2),27),B=((0,-23,2.7),(0,0,4.5),27)),
   'p':dict(t=(800,1250),A=((-13,-80,4.2),(0,0,15.5),30),B=((0,-32.5,3.1),(0,0,7.0),39))}
def approche(v,t):
    a,b=V[v]['A'],V[v]['B'];e=lis(t);vise(mix(a[0],b[0],e),mix(a[1],b[1],e),a[2]+(b[2]-a[2])*e);ouvre(-1,0)
def entree(v,d,t):
    b=V[v]['B'];x=PX[d];e=t*t*(3-2*t);bx=min(1,t*1.55);ex=bx*bx*(3-2*bx)
    y=b[0][1]+(4.5-b[0][1])*e;p=(x*ex,y,b[0][2]+(2.6-b[0][2])*e)
    q=(x*ex,y+30,p[2]+((b[1][2]-b[0][2])*30/-b[0][1])*(1-ex));vise(p,q,b[2]);o=min(1,max(0,(t-.12)/.5));ouvre(d,1.42*o*o*(3-2*o))
