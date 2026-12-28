"""Moves through the shots without drawing them and lists everything that jumps on the screen from one picture to the next while it is calm before and after.
blender -b -P cache/pops.py -- <part i/n> [shots a,b]"""
import sys, os, re, time, runpy; R='../the-one-left-over'; sys.path.insert(0,R+'/tools')
g=runpy.run_path(R+'/tools/film.py',run_name='film_'); import bpy, numpy as np, cuts as C
setting, ready, SHOTS = g['setting'], g['ready'], g['SHOTS']
A=sys.argv[sys.argv.index('--')+1:]; i,n=map(int,A[0].split('/')); names=[x for x,_ in C.S]; names=A[1].split(',') if len(A)>1 else names; N=C.N12; FR={}
for f in range(N): FR.setdefault(C.shot(f),[]).append(f)
load=[0]*n; mine=[]
for x in sorted(names,key=lambda q:-len(FR[q])):
    j=load.index(min(load)); load[j]+=len(FR[x])+20
    if j==i: mine.append(x)
for nm in mine:
    t0=time.time(); place,make=SHOTS[nm]; setting(place); ready(1080,8); go=make(C.AT[nm],C.ENDS[nm]); sc=bpy.context.scene; last={}; D={}; pick={}
    for f in FR[nm]:
        go(f/12+1e-6); bpy.context.view_layer.update(); cam=sc.camera; W=np.linalg.inv(np.array(cam.matrix_world)); fo=cam.data.lens/36*1920; now={}
        for o in bpy.data.objects:
            if o.type!='MESH' or o.hide_render: continue
            v=o.data.vertices; m=len(v)
            if not 3<m<200000: continue
            P=np.empty(m*3,np.float32); v.foreach_get('co',P); P=P.reshape(-1,3)
            if o.name not in pick or pick[o.name][0]!=m: pick[o.name]=(m,np.unique(np.linspace(0,m-1,160).astype(int)))
            M=W@np.array(o.matrix_world); Q=P[pick[o.name][1]]@M[:3,:3].T+M[:3,3]; z=-Q[:,2]; ok=z>0.05; q=np.where(ok[:,None],Q[:,:2]/np.maximum(z,1e-3)[:,None]*fo,np.nan); q[(np.abs(q[:,0])>1000)|(np.abs(q[:,1])>580)]=np.nan; now[o.name]=q
        for k,q in now.items():
            if k in last and len(last[k])==len(q): d=np.linalg.norm(q-last[k],axis=1); D.setdefault(k,{})[f]=float(np.nanmax(d)) if np.isfinite(d).any() else 0.0
        last=now
    out=[]
    for k,d in D.items():
        for f,x in d.items():
            nb=[d.get(f+j,0.0) for j in (-2,-1,1,2)]; b=max(nb[1],nb[2])
            if x>12 and x>3.5*b+3 and not re.search(r'lid|eye|glint|boot|fist|arm|mouth|lips|neck|leg|shin|thigh', k): out.append((f,k,x,b))
    by={}
    for f,k,x,b in out: by.setdefault(f,[]).append((x,k,b))
    print('INFO POPS %-9s %4d pictures %5.0f s:'%(nm,len(FR[nm]),time.time()-t0),'; '.join('%.2fs f%d '%(f/12,f)+', '.join('%s %.0fpx (else %.0f)'%(k,x,b) for x,k,b in sorted(v)[::-1][:4])+(' +%d'%(len(v)-4) if len(v)>4 else '') for f,v in sorted(by.items())) or 'none',flush=True)
