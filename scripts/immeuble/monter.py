# Monte les films calculés par films.py dans public/films/ (60 images par seconde). Usage : python monter.py <dossier Blender> [la|ld|pa|pd]
import os,subprocess,sys
from PIL import Image
B=sys.argv[1];quoi=sys.argv[2:] or ['la','ld','pa','pd'];D='public/films/';os.makedirs(D,exist_ok=True)
def film(source,nom,crf,ips=30):
    v=['ffmpeg','-v','error','-y','-framerate',str(ips),'-i',f'{B}/film/{source}/%03d.png','-an','-vf','minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    a=subprocess.Popen(v+['-c:v','libx264','-preset','slow','-crf',str(crf),'-movflags','+faststart',D+nom+'.mp4'])
    subprocess.run(v+['-c:v','libvpx-vp9','-b:v','0','-crf',str(crf+11),'-row-mt','1','-cpu-used','4',D+nom+'.webm'],check=True);assert a.wait()==0
def image(source,nom,q=84):Image.open(f'{B}/im/{source}.png').convert('RGB').save(D+nom+'.webp',quality=q,method=6)
for x in quoi:
    v=x[0]
    if x[1]=='a':
        film(v+'a',v,20,33);image(v+'a00',v+'-debut');image(v+'-fin' if os.path.exists(f'{B}/im/{v}-fin.png') else v+'a27',v+'-fin')
    else:
        for d in '012':film(v+d,v+d,23)
