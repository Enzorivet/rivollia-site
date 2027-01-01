"""Fabrique relief.png (altitudes x 16, rangées dans le rouge et le vert) depuis les Terrain Tiles. À lancer dans un dossier vide, puis copier relief.png dans src/images/."""
import os
os.makedirs("t", exist_ok=True)
import math,subprocess
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image
import numpy as np
Z=11;O,E_,S_,N_=4.02,4.78,44.34,44.86
n=2**Z*256
X=lambda lo:(lo+180)/360*n
Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
x0,x1,y0,y1=X(O),X(E_),Y(N_),Y(S_)
T=[(x,y) for x in range(int(x0//256),int(x1//256)+1) for y in range(int(y0//256),int(y1//256)+1)]
def d(t):
    f=f't/{t[0]}_{t[1]}.png';subprocess.run(['curl','-sf','-m','30','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png']);return f
with P(8) as p:list(p.map(d,T))
ax,ay=min(t[0] for t in T),min(t[1] for t in T)
im=Image.new('RGB',((max(t[0] for t in T)-ax+1)*256,(max(t[1] for t in T)-ay+1)*256))
for t in T:im.paste(Image.open(f't/{t[0]}_{t[1]}.png').convert('RGB'),((t[0]-ax)*256,(t[1]-ay)*256))
a=np.asarray(im).astype(float);h=a[...,0]*256+a[...,1]+a[...,2]/256-32768
h=h[int(y0-ay*256):int(y1-ay*256),int(x0-ax*256):int(x1-ax*256)]
print(h.shape,h.min(),h.max())
g=Image.fromarray(h.astype('float32')).resize((440,round(440*h.shape[0]/h.shape[1])),Image.LANCZOS)
h=np.asarray(g);h=np.clip(h,0,None);print(h.shape)
from PIL import ImageFilter
v=np.round(h*16).astype(int)
o=np.zeros(h.shape+(3,),'uint8');o[...,0]=v>>8;o[...,1]=v&255
Image.fromarray(o).save('relief.png',optimize=True)
