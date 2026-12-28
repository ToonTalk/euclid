import sys; R='../last-lighthouse'; sys.path.insert(0,R+'/tools'); import runpy; g=runpy.run_path(R+'/tools/film.py',run_name='x'); import bpy, numpy as np, space, timing as T; from stage import setup
for nm,t in (('keeper',148.5),('however',351.0),('hammer',T.ENDS['hammer']-0.1),('hammer',T.AT['hammer']+0.5),('mine',T.ENDS['mine']-0.5),('end',T.ENDS['end']-3)):
    bpy.ops.wm.read_factory_settings(use_empty=True); space._f.clear(); space._tw.clear(); setup(640,360,4); go=g['SHOTS'][nm](); go(t); bpy.context.view_layer.update(); L=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('hammer')]
    if not L: print('REACH',nm,'no hammer'); continue
    h=L[0]; dg=bpy.context.evaluated_depsgraph_get(); P=np.array([(h.matrix_world@v.co)[:] for v in h.data.vertices]); lo=P[P[:,2].argmin()]; c=P[P[:,2]<P[:,2].min()+0.02].mean(0); h.hide_viewport=True; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    from mathutils import Vector; r=[]
    for q in (c,lo): hit,loc,nr,ix,ob,_=bpy.context.scene.ray_cast(dg,Vector((q[0],q[1],lo[2]+0.6)),Vector((0,0,-1))); r.append((ob.name if hit else None,round(loc[2],3)))
    print('REACH',nm,'lowest point of the hammer',np.round(lo,3),'below it',r,flush=True)
