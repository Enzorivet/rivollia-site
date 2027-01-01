import numpy as np, cv2, os, bpy
from mathutils import Matrix
# Carte des positions : chaque pixel donne le point exact de la scène qu'il montre.
B0=3000.
m=bpy.data.materials.new('pos');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
g=t.nodes.new('ShaderNodeNewGeometry');o=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission');ad=t.nodes.new('ShaderNodeVectorMath');ad.operation='ADD';ad.inputs[1].default_value=(B0,)*3
t.links.new(g.outputs['Position'],ad.inputs[0]);t.links.new(ad.outputs[0],em.inputs['Color']);t.links.new(em.outputs[0],o.inputs['Surface'])
def geometrie(actif=True):
    c=S.cycles
    if actif:
        S.view_layers[0].material_override=m;c.max_bounces=0;c.use_denoising=False;c.use_adaptive_sampling=False;c.sample_clamp_indirect=0;c.pixel_filter_type='BOX';c.filter_width=.01
        for n in w.node_tree.nodes:
            if n.type=='BACKGROUND':n.inputs['Strength'].default_value=0
def positions(W,H,f='/dev/shm/pos.exr'):
    r=S.render;r.resolution_x=W;r.resolution_y=H;S.cycles.samples=1;i=r.image_settings;i.file_format='OPEN_EXR';i.color_mode='RGB';i.color_depth='32';r.filepath=f;bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f);a=np.empty(W*H*im.channels,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
    a=a.reshape(H,W,-1)[::-1,:,:3].astype(np.float32);ciel=a[...,2]<10;a=a-B0;a[ciel]=np.nan;return a
def camera(W,H):
    dg=bpy.context.evaluated_depsgraph_get();P=S.camera.calc_matrix_camera(dg,x=W,y=H)@S.camera.matrix_world.inverted();return np.array(P,np.float64)
