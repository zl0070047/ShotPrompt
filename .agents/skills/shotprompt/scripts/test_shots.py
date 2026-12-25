import json
import unittest
from pathlib import Path
from copy import deepcopy
import director
from quality import check
from shot_audit import assess, reviewed, hash_of, ROLES
from route import resolve

ROOT=Path(__file__).resolve().parents[1]/'references'
class Shots(unittest.TestCase):
    def setUp(self):
        self.b,self.p=[json.loads((ROOT/('demo-'+k+'.json')).read_text()) for k in ('brief','plan')]
        self.t=(ROOT/'demo-exec.txt').read_text()
    def test_original(self):
        self.assertEqual(assess(self.b,self.p,self.t),[])
    def test_legacy(self):
        self.assertTrue(check(self.b,self.t))
    def test_worse(self):
        for bad in ('全程慢动作静止展示','慢镜头','升格展示','slow motion','改为慢放'):
            with self.subTest(bad=bad):
                t=self.t.replace('低机位',bad+'，低机位')
                self.assertTrue(any('速度冲突' in e for e in assess(self.b,self.p,t)))
    def test_slow_allowed(self):
        self.b['shots'][0].update(pace='slow',reason='委托明确要求此镜慢放')
        self.assertFalse(assess(self.b,self.p,self.t.replace('低机位','慢放，低机位')))
    def test_negation(self):
        self.assertFalse(assess(self.b,self.p,'禁止慢动作、静止展示。'+self.t))
    def test_camera_conflict(self):
        for t in [self.t.replace('低机位','全程固定机位，低机位'),'全程固定机位。'+self.t]:
            self.assertTrue(any('摄影矛盾' in x for x in assess(self.b,self.p,t)))
        for t in ['禁止全程固定机位。'+self.t, self.t.replace('低机位','先固定机位再跟拍，低机位'), self.t+'，全程固定机位']:
            self.assertFalse(assess(self.b,self.p,t))
    def test_format(self):
        self.b['format']='竖屏'
        self.assertTrue(assess(self.b,self.p,self.t))
    def test_copy_recovery(self):
        import tempfile
        from recover import recover
        with tempfile.TemporaryDirectory() as d:
            a,c=Path(d)/'copy',Path(d)/'restored'
            args=(ROOT/'demo-brief.json',ROOT/'demo-plan.json',ROOT/'demo-exec.txt',a,c)
            a.write_text(self.t.replace('再追平',''))
            recover(*args)
            self.assertEqual(c.read_text(),self.t)
            with self.assertRaises(FileExistsError):
                recover(*args)
            a.write_text(self.t+'全程固定机位')
            with self.assertRaises(ValueError):
                recover(*args)
    def test_pause(self):
        self.b['shots'][1]['pace']='hold'
        self.assertFalse(assess(self.b,self.p,self.t.replace('门内固定','静止展示，门内固定')))
    def test_moved(self):
        t=self.t.replace('车尾擦过门底','')+'车尾擦过门底'
        self.assertTrue(any('feedback' in e for e in assess(self.b,self.p,t)))
    def test_drop(self):
        for s in self.p['shots']:
            for part in [s['camera'],s['sound'],s['bridge']]+[a[1] for a in s['actions']]:
                self.assertTrue(assess(self.b,self.p,self.t.replace(part,'')))
    def test_simultaneous(self):
        s=self.p['shots'][0]
        s['actions']=[[1,'全速出发'],[1,'镜头跟拍']]
        self.assertTrue(assess(self.b,self.p,director.render(self.p)[0]))
    def test_order(self):
        s=self.p['shots'][0]
        p=deepcopy(self.p)
        p['shots'][0]['actions'].reverse()
        self.assertTrue(assess(self.b,self.p,director.render(p)[0]))
    def test_wrong_time(self):
        self.assertTrue(assess(self.b,self.p,self.t.replace('0–4秒','0–3秒')))
    def test_state(self):
        self.p['shots'][1]['in']=dict(self.p['initial'])
        with self.assertRaises(ValueError):
            assess(self.b,self.p,self.t)
    def test_plan_alone(self):
        self.p['shots'][0].update(pace='fast',actions=[[1,'慢动作静止展示']])
        with self.assertRaises(ValueError):
            director.validate(self.p)
    def test_review(self):
        self.b['narrative']=False
        d=hash_of(self.b,self.p,self.t)
        r={k:dict(verdict='通过',method_type='自检',by_shot=['测试一','测试二'],evidence_note='测试记录') for k in ROLES}
        r['digest']=d
        self.assertFalse(reviewed(r,self.b,d))
        self.assertTrue(reviewed(r,self.b,hash_of(self.b,self.p,self.t+'变化')))
        r['motion']['verdict']='退回'
        self.assertTrue(reviewed(r,self.b,d))
        self.b['narrative']=True
        self.assertTrue(any('audience' in e for e in reviewed(r,self.b,d)))
    def test_tempo_routes(self):
        for key in ("video","sequence","director","fx","review"):
            self.assertIn("references/tempo.md",resolve(key)["required_refs"])
        for key in ("still","mj"):
            self.assertNotIn("references/tempo.md",resolve(key)["required_refs"])
    def test_routes(self):
        for key in ['video','sequence','director','fx','review']:
            self.assertIn('references/per-shot.md',resolve(key)['required_refs'])
        self.assertNotIn('references/per-shot.md',resolve('still')['required_refs'])
if __name__=='__main__':
    unittest.main()
