"""No Blender required: verifies clip data and GLB container with fake static nodes."""
import math, tempfile, unittest, struct
from pathlib import Path
from mascot.animations import CLIPS,samples
from mascot.glb_clips import append_clips,read_glb,write_glb,euler_q

class TestClips(unittest.TestCase):
    def test_channels(self):
        controls=sorted({key for name in CLIPS for key,path in samples(name)[1][0]})
        rest={n:{'translation':[.1,.2,.3],'rotation':[.1,-.2,.3],'scale':[1,1,1]} for n in controls}
        nodes=[{'name':'Festivo_'+n+'.001','translation':v['translation'],'rotation':euler_q(v['rotation']),'extras':{'festivo_control':n}} for n,v in rest.items()]
        data={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'buffers':[{'byteLength':4}]}
        with tempfile.TemporaryDirectory() as folder:
            a=Path(folder)/'a.glb'; b=Path(folder)/'b.glb'
            write_glb(a,data,b'\0'*4); manifest=append_clips(a,b,rest); doc,buf=read_glb(b)
            self.assertEqual(set(CLIPS),{x['name'] for x in doc['animations']}); self.assertEqual(len(manifest),len(CLIPS))
            self.assertEqual(doc['nodes'][-1]['name'],'Festivo_YUp'); self.assertEqual(doc['buffers'][0]['byteLength'],len(buf))
            for anim in doc['animations']:
                targets=set()
                for ch in anim['channels']:
                    target=ch['target']; k=(target['node'],target['path']); self.assertNotIn(k,targets); targets.add(k)
                    sampler=anim['samplers'][ch['sampler']]; inp=doc['accessors'][sampler['input']]; out=doc['accessors'][sampler['output']]
                    self.assertEqual(inp['count'],out['count']); self.assertAlmostEqual(inp['max'][0],CLIPS[anim['name']][0]); self.assertEqual(inp['min'],[0.0])
                    view=doc['bufferViews'][out['bufferView']]; self.assertEqual(view['byteOffset']%4,0); self.assertLessEqual(view['byteOffset']+view['byteLength'],len(buf))
                    if target['path']=='rotation':
                        for i in range(out['count']): self.assertAlmostEqual(sum(x*x for x in struct.unpack_from('<4f',buf,view['byteOffset']+16*i)),1,places=5)
                if anim['name']=='Talk': self.assertEqual({doc['nodes'][i]['name'] for i,p in targets},{'Festivo_Mouth'})
                if anim['name']=='Blink': self.assertEqual({doc['nodes'][i]['name'] for i,p in targets},{'Festivo_Eye_L','Festivo_Eye_R'})
    def test_all_samples(self):
        for n,(duration,loop) in CLIPS.items():
            times,poses=samples(n); self.assertEqual(times[0],0); self.assertAlmostEqual(times[-1],duration)
            self.assertTrue(all(all(math.isfinite(x) for v in p.values() for x in v) for p in poses))
            if loop: self.assertEqual(poses[0],poses[-1])
if __name__=='__main__': unittest.main()
