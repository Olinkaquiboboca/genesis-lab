"""Adapt the original CC BY Suit GLB (Quaternius). No Blender or network needed.
Usage: python tools/build_nexo_model.py /path/to/original.glb
Only neutral/idle/interact/wave clips are shipped. NumPy is not needed.
"""
import hashlib,json,struct,sys,copy,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA='12aece21fecd08fb079d2fa390faa40c705e26ea8f779b5005b8bf6cbe501837'

def load(path):
    b=path.read_bytes(); magic,version,length,n,kind=struct.unpack_from('<4s4I',b)
    assert magic==b'glTF' and version==2 and length==len(b) and kind==0x4e4f534a
    j=json.loads(b[20:20+n]); size,kind=struct.unpack_from('<II',b,20+n); assert kind==0x004e4942
    return j,b[28+n:28+n+size]

def build(path):
    j,old=load(path); original=hashlib.sha256(path.read_bytes()).hexdigest()
    if original!=SOURCE_SHA:raise ValueError('Use the original Suit GLB from the Genesis Lab cast.')
    assert [m['name'] for m in j['meshes']]==['Suit_Body','Suit_Feet','Suit_Legs','Suit_Head']
    # glTF base colors are linear. Each material is local to the relevant garment.
    palette={'coat':(.82,.87,.84),'scrubs':(.045,.25,.26),'cuff':(.67,.74,.72),'trousers':(.045,.115,.14),'shoe':(.025,.045,.055),'hair':(.075,.042,.025),'badge':(.045,.29,.31),'badge-mark':(.86,.92,.88)}
    def mat(name):
        j['materials'].append({'name':'Nexo_'+name,'pbrMetallicRoughness':{'baseColorFactor':[*palette[name],1],'metallicFactor':0,'roughnessFactor':.84}}); return len(j['materials'])-1
    ids={k:mat(k) for k in palette}
    body,feet,legs,head=j['meshes']
    body['primitives'][0]['material']=ids['coat'];body['primitives'][1]['material']=ids['scrubs'];feet['primitives'][0]['material']=ids['shoe'];legs['primitives'][0]['material']=ids['trousers'];head['primitives'][1]['material']=ids['hair']
    j['animations']=[a for a in j['animations'] if a['name'].split('|')[-1] in {'Idle','Idle_Neutral','Interact','Wave'}]
    for a in j['animations']:a['name']=a['name'].split('|')[-1]
    # Chest badge in original bind coordinates, weighted to the existing Chest bone.
    # Find the forward surface of the jacket by ray-casting along -Y at (x,z).
    def read(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; f={5126:'f',5123:'H'}[a['componentType']];return list(struct.iter_unpack('<'+f*k,old[v.get('byteOffset',0)+a.get('byteOffset',0):v.get('byteOffset',0)+a.get('byteOffset',0)+a['count']*struct.calcsize('<'+f*k)]))
    p=body['primitives'][0]; pos=read(p['attributes']['POSITION']); ix=[x[0] for x in read(p['indices'])]; joints=read(p['attributes']['JOINTS_0']); weights=read(p['attributes']['WEIGHTS_0'])
    def surface(x,z):
        hits=[]
        for i in range(0,len(ix),3):
            aa,bb,cc=[pos[q] for q in ix[i:i+3]]; a,b,c=aa,bb,cc
            det=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
            if abs(det)<1e-15:continue
            u=((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/det;v=((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/det;w=1-u-v
            if min(u,v,w)>=-1e-6:
                hits.append((u*a[1]+v*b[1]+w*c[1],ix[i:i+3],(u,v,w)))
        if not hits:return None
        y,vs,ws=min(hits,key=lambda h:h[0]); acc={}
        for vert,coef in zip(vs,ws):
            for ji,wi in zip(joints[vert],weights[vert]):acc[ji]=acc.get(ji,0)+max(0,coef)*wi
        ordered=sorted(acc,key=acc.get,reverse=True)[:4]; vals=[acc[k] for k in ordered]; total=sum(vals);return y,tuple((ordered+[0]*4)[:4]),tuple(([v/total for v in vals]+[0.]*4)[:4])
    # Choose a coherent jacket patch; keep all four corners on fabric.
    location=None
    for x in [.00068,.00083,.00055,.001]:
        for z in [.01385,.01405,.0136,.01425]:
            if all(surface(x+dx,z+dz) for dx in [-.00024,.00024] for dz in [-.00028,.00028]):location=(x,z);break
        if location:break
    assert location,'no jacket patch found'
    extra=bytearray()
    def append(rows,typ,comp,target):
        k=len(rows[0]); fmt='<'+{5126:'f',5123:'H'}[comp]*k
        while (len(old)+len(extra))%4:extra.append(0)
        offset=len(old)+len(extra); data=b''.join(struct.pack(fmt,*r) for r in rows);extra.extend(data)
        vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(data),'target':target}); a={'bufferView':vi,'componentType':comp,'count':len(rows),'type':typ}
        if typ=='VEC3' and target==34962:a.update(min=[min(r[i] for r in rows) for i in range(3)],max=[max(r[i] for r in rows) for i in range(3)])
        j['accessors'].append(a);return len(j['accessors'])-1
    def badge(x,z,w,h,offset,material):
        coords=[(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)]
        points=[];js=[];ws=[]
        for xx,zz in coords:
            y,jj,ww=surface(xx,zz);points.append((xx,y-offset,zz));js.append(jj);ws.append(ww)
        body['primitives'].append({'attributes':{'POSITION':append(points,'VEC3',5126,34962),'NORMAL':append([(0.,-1.,0.)]*4,'VEC3',5126,34962),'JOINTS_0':append(js,'VEC4',5123,34962),'WEIGHTS_0':append(ws,'VEC4',5126,34962)},'indices':append([(0,),(1,),(2,),(0,),(2,),(3,)],'SCALAR',5123,34963),'material':material,'mode':4})
    x,z=location;badge(x,z,.00048,.00056,.000065,ids['badge']);badge(x,z,.00029,.000085,.000085,ids['badge-mark']);badge(x,z,.000085,.00029,.00009,ids['badge-mark'])
    # Extend the lower jacket into a medical-coat silhouette. No arm/neck
    # vertices are affected; retain original skin weights and topology.
    attr=body['primitives'][0]['attributes']; normals=read(attr['NORMAL']);new_pos=[];new_norm=[]
    for (x,y,z),(nx,ny,nz) in zip(pos,normals):
        # Hem extension with C1-continuous easing, wider around hips.
        t=max(0.,min(1.,(.0127-z)/.0014)); f=t*t*(3-2*t); df=(-6*t*(1-t)/.0014) if 0<t<1 else 0.
        sx=1+.43*f;sy=1+.44*f;zprime=z-.0010*f;xx=x*sx;yy=-.00065+(y+.00065)*sy
        # inverse-transpose of triangular Jacobian
        ax=nx/sx;ay=ny/sy;az=(nz-ax*x*.43*df-ay*(y+.00065)*.44*df)/(1-.0010*df);length=math.sqrt(ax*ax+ay*ay+az*az) or 1
        new_pos.append((xx,yy,zprime));new_norm.append((ax/length,ay/length,az/length))
    attr['POSITION']=append(new_pos,'VEC3',5126,34962);attr['NORMAL']=append(new_norm,'VEC3',5126,34962)
    # Compact unused animation data and unused material records.
    old+=extra; used=set()
    for m in j['meshes']:
        for p in m['primitives']:used.update(p['attributes'].values());used.add(p['indices'])
    for s in j['skins']:used.add(s['inverseBindMatrices'])
    for a in j['animations']:
        for s in a['samplers']:used.update((s['input'],s['output']))
    amap={a:i for i,a in enumerate(sorted(used))};j['accessors']=[j['accessors'][i] for i in sorted(used)]
    for m in j['meshes']:
        for p in m['primitives']:p['attributes']={k:amap[v] for k,v in p['attributes'].items()};p['indices']=amap[p['indices']]
    for s in j['skins']:s['inverseBindMatrices']=amap[s['inverseBindMatrices']]
    for a in j['animations']:
        for s in a['samplers']:s['input']=amap[s['input']];s['output']=amap[s['output']]
    vused=sorted({a['bufferView'] for a in j['accessors']});vmap={v:i for i,v in enumerate(vused)};views=[];buf=bytearray()
    for i in vused:
        v=copy.deepcopy(j['bufferViews'][i]); off=v.get('byteOffset',0);data=old[off:off+v['byteLength']]
        while len(buf)%4:buf.append(0)
        v['byteOffset']=len(buf);buf.extend(data);views.append(v)
    for a in j['accessors']:a['bufferView']=vmap[a['bufferView']]
    j['bufferViews']=views
    usedm=sorted({p['material'] for m in j['meshes'] for p in m['primitives']});mm={m:i for i,m in enumerate(usedm)};j['materials']=[j['materials'][m] for m in usedm]
    for m in j['meshes']:
        for p in m['primitives']:p['material']=mm[p['material']]
    j['buffers']=[{'byteLength':len(buf)}];j['asset']['copyright']='Quaternius, CC BY 3.0; Genesis Lab R79 medical adaptation';j['asset']['generator']='Genesis Lab R79 adaptation of Quaternius Suit';j['extras']={'source':'https://poly.pizza/m/sOUciDsoVV','source_sha256':original,'license':'CC-BY-3.0','license_url':'https://creativecommons.org/licenses/by/3.0/','adaptation':'extended white medical jacket, teal shirt, dark trousers, brown hair, skinned badge; four original animation clips'}
    raw=json.dumps(j,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4);buf.extend(b'\0'*((-len(buf))%4))
    out=struct.pack('<4s4I',b'glTF',2,28+len(raw)+len(buf),len(raw),0x4e4f534a)+raw+struct.pack('<II',len(buf),0x004e4942)+buf
    target=ROOT/'lab/assets/nexo/doctor.glb';target.write_bytes(out);print(json.dumps({'source_sha256':original,'sha256':hashlib.sha256(out).hexdigest(),'bytes':len(out),'triangles':sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']),'clips':[a['name'] for a in j['animations']],'badge':location}))
if __name__=='__main__':build(Path(sys.argv[1]))
