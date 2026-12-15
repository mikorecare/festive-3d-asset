"""Attach explicit glTF TRS animation channels to a static Blender GLB.
This avoids Blender-version-dependent NLA track merging. Export must be Z-up
(export_yup=False); this module adds a single Y-up wrapper for web use.
"""
import json, math, struct
from pathlib import Path
from .animations import CLIPS,samples

def read_glb(path):
    raw=Path(path).read_bytes(); magic,version,length=struct.unpack_from('<4sII',raw)
    if (magic,version,length)!=(b'glTF',2,len(raw)): raise ValueError('Invalid GLB')
    pos=12; chunks={}
    while pos<len(raw):
        n,kind=struct.unpack_from('<I4s',raw,pos); pos+=8
        chunks[kind]=raw[pos:pos+n]; pos+=n
    return json.loads(chunks[b'JSON']),bytearray(chunks.get(b'BIN\x00',b''))

def write_glb(path,d,b):
    j=json.dumps(d,separators=(',',':'),ensure_ascii=True).encode(); j+=b' '*((-len(j))%4)
    b=bytes(b)+b'\0'*((-len(b))%4)
    data=struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\x00')+b
    Path(path).write_bytes(struct.pack('<4sII',b'glTF',2,12+len(data))+data)

def qmul(a,b):
    x,y,z,w=a; X,Y,Z,W=b
    return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)

def euler_q(v):
    x,y,z=[n/2 for n in v]
    return qmul(qmul((0,0,math.sin(z),math.cos(z)),(0,math.sin(y),0,math.cos(y))),(math.sin(x),0,0,math.cos(x)))

def append_clips(source,destination,rest):
    d,b=read_glb(source)
    if len(d.get('buffers',[]))!=1 or 'uri' in d['buffers'][0]: raise ValueError('Expected one embedded GLB buffer')
    if d.get('animations'): raise ValueError('Static input must not contain animations')
    # Trim original padding before appending aligned buffers.
    del b[d['buffers'][0]['byteLength']:]
    nodes=d['nodes']; byname={}
    # Only explicit rig controls are animation targets. Decorative mesh names
    # may repeat (e.g. Blender eyelets with .001 suffixes).
    for i,n in enumerate(nodes):
        control=n.get('extras',{}).get('festivo_control')
        if control not in rest:
            continue
        name='Festivo_'+control
        if name in byname:
            raise ValueError('Duplicate animated control: '+name)
        byname[name]=i
        n['name']=name
    # Give static nodes unique names without changing their indices or hierarchy.
    used=set(byname) | {'Festivo_YUp'}
    control_indices=set(byname.values())
    for i,n in enumerate(nodes):
        if i in control_indices:
            continue
        base=n.get('name') or 'Festivo_Static_'+str(i)
        name=base
        suffix=1
        while name in used:
            name=base+'__mesh_'+str(suffix)
            suffix+=1
        n['name']=name
        used.add(name)
    for key,r in rest.items():
        name='Festivo_'+key
        if name not in byname: raise ValueError('Missing exported control: '+name)
        n=nodes[byname[name]]
        if 'matrix' in n: raise ValueError('Control must export as TRS: '+name)
        loc=n.get('translation',[0,0,0]); q=n.get('rotation',[0,0,0,1]); expected=euler_q(r['rotation'])
        # Catch coordinate-system or exporter changes instead of emitting wrong motion.
        if max(abs(x-y) for x,y in zip(loc,r['translation']))>1e-4 or abs(sum(x*y for x,y in zip(q,expected)))<.9999:
            raise ValueError('Unexpected static local transform; verify export_yup=False: '+name)
    def accessor(values,width,kind,bounds=False):
        flat=[v for row in values for v in row] if width>1 else list(values)
        b.extend(b'\0'*((-len(b))%4)); offset=len(b)
        b.extend(struct.pack('<%sf'%len(flat),*flat))
        views=d.setdefault('bufferViews',[]); vi=len(views); views.append({'buffer':0,'byteOffset':offset,'byteLength':len(flat)*4})
        acc=d.setdefault('accessors',[]); ai=len(acc)
        a={'bufferView':vi,'componentType':5126,'count':len(values),'type':kind}
        if bounds: a.update(min=[min(values)],max=[max(values)])
        acc.append(a); return ai
    d['animations']=[]
    for name,(duration,loop) in CLIPS.items():
        times,poses=samples(name); tin=accessor(times,1,'SCALAR',True)
        animation={'name':name,'channels':[],'samplers':[],'extras':{'loop':loop,'inPlace':True}}
        for key,path in sorted(poses[0]):
            r=rest[key]; vals=[]
            for pose in poses:
                v=pose[key,path]
                if path=='rotation':
                    v=euler_q(tuple(a+b for a,b in zip(r['rotation'],v)))
                    if vals and sum(a*b for a,b in zip(vals[-1],v))<0: v=tuple(-x for x in v)
                elif path=='translation': v=tuple(a+b for a,b in zip(r['translation'],v))
                else: v=tuple(a*b for a,b in zip(r['scale'],v))
                vals.append(v)
            out=accessor(vals,4 if path=='rotation' else 3,'VEC4' if path=='rotation' else 'VEC3')
            si=len(animation['samplers']); animation['samplers'].append({'input':tin,'output':out,'interpolation':'LINEAR'})
            animation['channels'].append({'sampler':si,'target':{'node':byname['Festivo_'+key],'path':path}})
        d['animations'].append(animation)
    # Convert entire Blender Z-up character to glTF Y-up: front -Y becomes +Z.
    for scene in d['scenes']:
        children=scene.get('nodes',[]); index=len(nodes)
        nodes.append({'name':'Festivo_YUp','rotation':[-math.sqrt(.5),0,0,math.sqrt(.5)],'children':children})
        scene['nodes']=[index]
    d['buffers'][0]['byteLength']=len(b)
    write_glb(destination,d,b)
    return [{'name':n,'seconds':v[0],'loop':v[1],'channels':len(a['channels'])} for (n,v),a in zip(CLIPS.items(),d['animations'])]
