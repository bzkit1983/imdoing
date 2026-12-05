"""Prototype voxelizer + preview renderer (NOT glbkit).
blender -b -P voxelize_prop.py -- voxelize <glb> <out_dir>      -> vox_s1.npz, vox_s2.npz (labels at fine 1-unit grid, then coarse)
blender -b -P voxelize_prop.py -- render <out_dir> <kind> <what>
kind: smooth|s1|s2|oldvox ; what: facings|hero|stock
Units: model squashed to 256x(86)x144 voxels (x,y scale 1.2->256, z 1.13->144). Origin bottom centre. Front = -Y.
"""
import bpy, sys, math, os, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
cmd=args[0]
W,H=1.2,1.13; K=256/W; KZ=144/H
NX,NY,NZ=256,88,144   # fine grid, centred on x,y (y -44..44), z 0..144

def srgb(c):
    return tuple(int(round(255*(12.92*v if v<=0.0031308 else 1.055*v**(1/2.4)-0.055))) for v in c[:3])

def voxelize(glb,out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc=bpy.context.scene
    world=[o for o in sc.objects if o.name=='WORLD'][0]; world.scale=(K,K,KZ)
    bpy.context.view_layer.update()
    lab=np.zeros((NX,NY,NZ),np.uint8); pal=[(0,0,0)]; mats={}
    meshes=sorted([o for o in sc.objects if o.type=='MESH'],key=lambda o:o.name)
    for o in meshes:
        m=o.data.materials[0]; key=m.name
        if key not in mats:
            bsdf=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
            mats[key]=len(pal); pal.append(srgb(bsdf.inputs['Base Color'].default_value))
        idx=mats[key]
        mw=o.matrix_world
        verts=[mw@v.co for v in o.data.vertices]
        polys=[tuple(p.vertices) for p in o.data.polygons]
        bvh=BVHTree.FromPolygons(verts,polys)
        xs=[v.x for v in verts]; ys=[v.y for v in verts]
        ix0=max(int(math.floor(min(xs)+128)),0); ix1=min(int(math.ceil(max(xs)+128)),NX-1)
        iy0=max(int(math.floor(min(ys)+44)),0); iy1=min(int(math.ceil(max(ys)+44)),NY-1)
        for ix in range(ix0,ix1+1):
            for iy in range(iy0,iy1+1):
                px=ix-128+0.5; py=iy-44+0.5
                hits=[]; org=Vector((px,py,-5.0)); d=Vector((0,0,1))
                while True:
                    h=bvh.ray_cast(org,d)
                    if h[0] is None: break
                    hits.append(h[0].z); org=h[0]+d*1e-4
                    if len(hits)>40: break
                if len(hits)<2: continue
                for a,b in zip(hits[0::2],hits[1::2]):
                    z0=int(math.ceil(a-0.5)); z1=int(math.floor(b-0.5))
                    if z1>=z0: lab[ix,iy,max(z0,0):min(z1,NZ-1)+1]=idx
    np.savez(os.path.join(out,'fine.npz'),lab=lab,pal=np.array(pal,np.uint8))
    print('FINE occupied',int((lab>0).sum()),'palette',pal)

def coarsen(lab,s,thr):
    if s==1: return lab
    nx,ny,nz=lab.shape[0]//s,lab.shape[1]//s,lab.shape[2]//s
    r=lab[:nx*s,:ny*s,:nz*s].reshape(nx,s,ny,s,nz,s)
    occ=(r>0).sum(axis=(1,3,5))
    out=np.zeros((nx,ny,nz),np.uint8)
    # mode of nonzero labels
    for c in range(1,int(lab.max())+1):
        cnt=(r==c).sum(axis=(1,3,5))
        better=cnt>0
        if c==1: best=cnt; out[(cnt>=thr)]=c
        else:
            cur=np.zeros_like(cnt)
            # compare with count of current label
            cl=out.astype(int)
            curcnt=np.zeros_like(cnt)
            for c2 in range(1,c):
                curcnt=np.where(out==c2,(r==c2).sum(axis=(1,3,5)),curcnt)
            win=(cnt>=thr)&(cnt>curcnt)
            out[win]=c
    # thin-feature priority (mint clips idx2, eucalyptus fascia idx7): keep them if >=2 fine voxels fall in the cell
    for c in (2,7):
        cnt=(r==c).sum(axis=(1,3,5)); out[cnt>=2]=c
    return out

def voxel_mesh(lab,pal,s,name,tint=0.05,origin=(-128,-44,0),flipy=False):
    """lab[ix,iy,iz] -> mesh with exposed faces only, one material per palette index, per-voxel tint via 2 shade variants."""
    nx,ny,nz=lab.shape
    P=np.pad(lab,1)
    vs=[];fs=[];fm=[]
    dirs=[((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),
          ((0,1,0),[(0,1,0),(0,1,1),(1,1,1),(1,1,0)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
          ((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)])]
    xs,ys,zs=np.nonzero(lab)
    for x,y,z in zip(xs,ys,zs):
        c=int(lab[x,y,z]); sh=(hash((x*73856093)^(y*19349663)^(z*83492791))%7)  # 0..6 shade variant
        for (dx,dy,dz),corn in dirs:
            if P[x+1+dx,y+1+dy,z+1+dz]==0:
                base=len(vs)
                for cx,cy,cz in corn:
                    X=(origin[0]+(x+cx)*s); Y=(origin[1]+(y+cy)*s); Z=(origin[2]+(z+cz)*s)
                    vs.append((X,-Y if flipy else Y,Z))
                f=[base,base+1,base+2,base+3]
                if flipy: f=f[::-1]
                fs.append(f); fm.append(c*7+sh)
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs)
    for i,f in enumerate(me.polygons): f.material_index=fm[i]
    uv=me.uv_layers.new(name='UVMap'); n=len(me.polygons)
    uv.data.foreach_set('uv',np.tile(np.array([0,0,1,0,1,1,0,1],np.float32),n))
    return me,fm

def make_materials(pal,tint,seam=0.16,bw=0.07):
    mats=[]
    for c in range(len(pal)):
        for sh in range(7):
            m=bpy.data.materials.new(f'm{c}_{sh}'); m.use_nodes=True
            nt=m.node_tree; b=nt.nodes['Principled BSDF']
            f=1.0+tint*(sh-3)/3.0
            col=[min(max((v/255.0)**2.2*f,0),1) for v in pal[c]]
            b.inputs['Roughness'].default_value=0.85
            if seam>0:
                uvn=nt.nodes.new('ShaderNodeUVMap'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uvn.outputs[0],sep.inputs[0])
                def mm(op,a,bv=None,val=None):
                    n=nt.nodes.new('ShaderNodeMath'); n.operation=op
                    if a is not None: nt.links.new(a,n.inputs[0])
                    if bv is not None: nt.links.new(bv,n.inputs[1])
                    if val is not None: n.inputs[1].default_value=val
                    return n.outputs[0]
                u=sep.outputs[0]; v=sep.outputs[1]
                nu=mm('SUBTRACT',None,u); nt.nodes[-1].inputs[0].default_value=1.0
                nv=mm('SUBTRACT',None,v); nt.nodes[-1].inputs[0].default_value=1.0
                mn=mm('MINIMUM',mm('MINIMUM',u,nu),mm('MINIMUM',v,nv))
                edge=mm('LESS_THAN',mn,None,bw)
                fac=mm('SUBTRACT',None,edge); nt.nodes[-1].inputs[0].default_value=1.0
                fac=mm('MULTIPLY',fac,None,-seam); 
                fac=mm('ADD',fac,None,1.0)
                mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'
                mix.inputs[0].default_value=1.0; mix.inputs[6].default_value=(col[0],col[1],col[2],1)
                comb=nt.nodes.new('ShaderNodeCombineXYZ')
                nt.links.new(fac,comb.inputs[0]); nt.links.new(fac,comb.inputs[1]); nt.links.new(fac,comb.inputs[2])
                nt.links.new(comb.outputs[0],mix.inputs[7]); nt.links.new(mix.outputs[2],b.inputs['Base Color'])
            else:
                b.inputs['Base Color'].default_value=(col[0],col[1],col[2],1)
            mats.append(m)
    return mats

# ---------- goods placeholders (voxel) ----------
def goods_vox(fill,s=1):
    """Return dict (x,y,z)->rgb of simple goods on boards (fine grid coords centred, z up), front edge placement."""
    boards=[0.131*KZ,0.480*KZ,0.828*KZ]
    sk=[('can',(217,96,31)),('snack',(237,173,38)),('cup',(38,89,191))]
    cells={}
    ycen=-0.14*K
    for bi in range(fill):
        top=int(round(boards[bi]))
        for si,x in enumerate((-90,-30,30,90)):
            t,col=sk[(bi+si)%3]
            for xx in range(-11,12):
                for yy in range(-11,12):
                    for zz in range(22):
                        if t=='can' and xx*xx+yy*yy<=8.8**2: cells[(x+xx,int(ycen)+yy,top+zz)]=col
                        elif t=='snack' and abs(xx)<=8 and abs(yy)<=3: cells[(x+xx,int(ycen)+yy,top+zz)]=col
                        elif t=='cup' and xx*xx+yy*yy<=(8+2*zz/22)**2: cells[(x+xx,int(ycen)+yy,top+zz)]=col
    return cells

# ---------- scene helpers ----------
def setup(res,ortho_world,az=0.0,el=45.0,target=(0,0,0)):
    sc=bpy.context.scene
    for o in list(sc.objects):
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=ortho_world; cd.clip_start=0.01; cd.clip_end=8000
    cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
    t=Vector(target); r=3000; a=az
    # 輕量 E 試驗：LS_PERSP_DIST>0 時改用局部透視相機（docs/alpha/art-perspective-lite-e.md）。
    # 透視強弱只由相機距離決定；視角只用來讓畫面範圍與正交版相同。預設 0＝原本的正交。
    pd=float(os.environ.get('LS_PERSP_DIST','0') or 0)
    if pd>0:
        cd.type='PERSP'; cd.sensor_fit='HORIZONTAL'; cd.angle=2*math.atan((ortho_world/2)/pd); r=pd
    d=Vector((math.sin(a)*math.cos(math.radians(el)),-math.cos(a)*math.cos(math.radians(el)),math.sin(math.radians(el))))
    cam.location=t+d*r; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sc.collection.objects.link(sun)
    L=Vector((-0.25,-0.55,0.80)).normalized(); sun.rotation_euler=(-L).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=1.7; sun.data.angle=math.radians(8)
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.92,0.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.5; sc.world=w
    sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'
    sc.render.film_transparent=True; sc.render.resolution_x=res; sc.render.resolution_y=res; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
def render(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)

def build_scene(kind,out,fill=0):
    """Create the object(s) for kind and return pivot."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    pivot=bpy.data.objects.new('PIVOT',None); sc.collection.objects.link(pivot)
    if kind=='smooth':
        bpy.ops.import_scene.gltf(filepath=os.path.join(out,'..','..','shelf_dry_empty.glb'))
        world=[o for o in sc.objects if o.name=='WORLD'][0]; world.parent=pivot; world.scale=(K,K,KZ)
        extra=goods_vox(fill) if fill else {}
        s=1; fine=None
    elif kind in('s1','s2','s1b','s2b'):
        s=int(kind[1]); d=np.load(os.path.join(out,'fine.npz')); pal=[tuple(int(v) for v in p) for p in d['pal']]
        lab=coarsen(d['lab'],s,{'s1':1,'s2':3,'s1b':1,'s2b':2}[kind])
        me,fm=voxel_mesh(lab,pal,s,'shelf',origin=(-128,-44,0))
        o=bpy.data.objects.new('shelf',me); sc.collection.objects.link(o); o.parent=pivot
        mats=make_materials(pal,0.14 if kind.endswith('b') else 0.07,seam=0.24 if kind.endswith('b') else 0.16,bw=0.09 if kind.endswith('b') else 0.07)
        for m in mats: me.materials.append(m)
        extra=goods_vox(fill) if fill else {}
    elif kind=='oldvox':
        sys.path.insert(0,'/workspace/wt-store-art/tools')
        import voxel_sprites as vs
        size,cells,pal=vs.read_vox(vs.SRC/'shelf_dry.vox')
        lab=np.zeros(size,np.uint8); 
        for (x,y,z),i in cells.items(): lab[x,y,z]=i
        # old vox: +Y = front (towards camera). flip y, centre
        me,fm=voxel_mesh(np.where(lab>0,lab,0).astype(np.uint8),[tuple(p) for p in pal],1,'old',origin=(-128,-64,0),flipy=True)
        o=bpy.data.objects.new('old',me); sc.collection.objects.link(o); o.parent=pivot
        # materials by palette index (up to 256 x 7 too heavy) -> use only used indices
        used=sorted(set(int(v) for v in fm)); 
        pal2=[tuple(p) for p in pal]
        mats=make_materials(pal2[:32],0.07)
        for m in mats: me.materials.append(m)
        extra={}
    # goods
    if extra:
        for (x,y,z),col in extra.items(): pass
        arr=np.zeros((256,100,170),np.uint8); cols=[(0,0,0)]; cmap={}
        for (x,y,z),col in extra.items():
            if col not in cmap: cmap[col]=len(cols); cols.append(col)
            arr[x+128,y+50,z]=cmap[col]
        me2,_=voxel_mesh(arr,cols,1,'goods',origin=(-128,-50,0))
        o2=bpy.data.objects.new('goods',me2); sc.collection.objects.link(o2); o2.parent=pivot
        for m in make_materials(cols,0.07): me2.materials.append(m)
    return pivot

def post_game(src_png,dst_png,dst_x4,w_scale=math.sqrt(0.5)):
    from PIL import Image  # blender python may lack PIL
if cmd=='voxelize':
    voxelize(args[1],args[2])
elif cmd=='render':
    out,kind,what=args[1:4]; fill=int(args[4]) if len(args)>4 else 0
    pivot=build_scene(kind,out,fill)
    sc=bpy.context.scene
    tag=f'{kind}'+(f'_fill{fill}' if what=='stock' else '')
    if what=='facings' or what=='stock':
        # game-matched projection: z 0.5px/voxel -> 0.707 px/world unit at 45deg, then x squashed by 1/sqrt2 in post
        for f in ((0,1,2,3) if what=='facings' else (0,1)):
            pivot.rotation_euler=(0,0,math.radians(90*f))
            for sf,t in ((4,'x4'),):
                res=240*sf
                setup(res,240/0.7071,target=(0,0,72))
                render(os.path.join(out,f'raw_{tag}_f{f}_{t}.png'))
    elif what=='hero':
        pivot.rotation_euler=(0,0,0)
        setup(1024,360,az=-math.radians(38),el=28,target=(0,0,72))
        render(os.path.join(out,f'hero_{tag}.png'))
