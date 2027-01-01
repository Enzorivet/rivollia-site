# Images clés en pleine qualité ; films.py en tire les films.
exec(open('film.py').read());S.cycles.adaptive_threshold=.1
def fait(n,f,w,h,s=22):
    if os.path.exists(n):return
    t=time.time();f();rendre(n+'.tmp.png',w,h,s);os.rename(n+'.tmp.png',n);print(n,round(time.time()-t),flush=True)
L=V['l']['t'];M=V['p']['t'];K=list(range(0,27,2))+[27]
for i in K:fait(f'im/la{i:02d}.png',lambda:approche('l',i/27),*L)
for d in range(3):
    for i in range(1,12,2):fait(f'im/l{d}{i:02d}.png',lambda:entree('l',d,(i+1)/12),*L)
for i in K:fait(f'im/pa{i:02d}.png',lambda:approche('p',i/27),*M)
fait('im/l-fin.png',lambda:approche('l',1),2400,1350,40)
for d in range(3):
    for i in range(1,12,2):fait(f'im/p{d}{i:02d}.png',lambda:entree('p',d,(i+1)/12),*M)
fait('im/p-fin.png',lambda:approche('p',1),1088,1700,40)
print('FINI',flush=True)
