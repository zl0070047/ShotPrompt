import json, unittest
from pathlib import Path
from quality import legacy_check as check
from route import resolve

class Quality(unittest.TestCase):
    def setUp(self):
        root=Path(__file__).resolve().parents[1]/'references'
        self.c=json.loads((root/'quality-example.json').read_text())
        self.t=(root/'quality-example.txt').read_text()
    def test_preproduction(self):
        for task in ("mj","video","sequence","director"):
            self.assertIn("references/preproduction.md",resolve(task)["required_refs"])
        text=(Path(__file__).resolve().parents[1]/"references/preproduction.md").read_text()
        for term in ("看图审查 → 完整导演稿","只写词不提交","不能记为图像通过","复用范围","实际尾帧"):
            self.assertIn(term,text)
    def test_pass(self):
        self.assertEqual(check(self.c,self.t),[])
    def test_change_scene(self):
        self.c['locks']={'摆荡':['右腰放索承重','腰索绷紧']}
        self.assertIn('未找到锁定证据 摆荡',check(self.c,self.t+'腰挂卷索器，全程跑步'))
        self.assertEqual(check(self.c,self.t+'腰索绷紧带动转弯'),[])
    def test_slow(self):
        self.assertIn('命中冲突 升格展示',check(self.c,self.t+'升格展示'))
    def test_lost_details(self):
        for k, quote in self.c['evidence'].items():
            self.assertIn('导演证据缺失 '+k,check(self.c,self.t.replace(quote,'')))
    def test_baseline(self):
        for k in ['case','baseline','review','speed','locks']:
            self.assertTrue(check({a:b for a,b in self.c.items() if a!=k},self.t))
    def test_route(self):
        for k in ['video','sequence','director','fx']:
            self.assertIn('references/quality.md',resolve(k)['required_refs'])
        self.assertIn('references/quality.md',resolve('review')['optional_refs'])
        self.assertNotIn('references/quality.md',resolve('still')['required_refs'])
if __name__=='__main__':
    unittest.main()
