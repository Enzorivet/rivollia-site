# Images clés en pleine qualité ; films.py en tire les films.
exec(open('film.py').read());S.cycles.adaptive_threshold=.1
def fait(n,f,w,h,s=22):
    if os.path.exists(n):return
    t=time.time();f();rendre(n+'.tmp.png',w,h,s);os.rename(n+'.tmp.png',n);print(n,round(time.time()-t),flush=True)
L=V['l']['t'];M=V['p']['t'];K=list(range(0,27,2))+[27]
# Le téléphone d'abord : l'approche, l'arrivée, puis chaque porte.
for v,T,fin in(('p',M,(1088,1700)),('l',L,(2400,1350))):
    for i in K:fait(f'im/{v}a{i:02d}.png',lambda:approche(v,i/27),*T)
    for d in range(len(PX)):
        for i in range(1,12,2):fait(f'im/{v}{d}{i:02d}.png',lambda:entree(v,d,(i+1)/12),*T)
    fait(f'im/{v}-fin.png',lambda:approche(v,1),*fin,40)
print('FINI',flush=True)
