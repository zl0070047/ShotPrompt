import json
import unittest
from pathlib import Path
from kling import inspect, classify
from route import resolve
from shot_audit import assess

R=Path(__file__).resolve().parents[1]/'references'
def read(name):
    return (R/name).read_text(encoding='utf-8').strip()

class Checks(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads(read('kling-demo.json'))
        self.text=read('kling-demo.txt')
        self.line,self.board=self.cfg['refs']
        self.cells=self.board['cells']

    def reject(self):
        self.assertTrue(inspect(self.cfg,self.text)['issues'])

    def test_demo(self):
        result=inspect(self.cfg,self.text)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['status'],'未提交')

    def test_receipts(self):
        for msg,status in [('Generation failed due to copyright restrictions. Credits have been refunded.','版权拒绝'),
             ('Task generation failed. Credits returned.','失败原因未明'),('无版权限制','待核'),
             ('处理中','处理中'),('内容未通过审核','内容审核'),('invalid parameter','参数异常'),
             ('积分不足','额度不足'),('网络错误','技术异常'),('生成成功','生成成功'),('???','待核'),('','无详情')]:
            with self.subTest(msg=msg):
                self.assertEqual(classify(msg)[0],status)

    def test_limit(self):
        for key in ['max_refs','max_seconds','max_chars']:
            self.cfg[key]=1
            self.reject()
            self.cfg.pop(key)

    def test_rights(self):
        self.cfg['rights']='unknown'
        self.reject()

    def test_subject(self):
        self.text=self.text.replace('后轮抓地','')
        self.reject()

    def test_single(self):
        self.line['role']='first'
        self.reject()

    def test_color(self):
        self.text=self.text.replace('首帧全彩','')
        self.reject()

    def test_slot(self):
        self.cells[1]['slot']='左格'
        self.reject()

    def test_board(self):
        self.board['role']='first'
        self.reject()

    def test_order(self):
        self.cells.reverse()
        self.reject()

    def test_time(self):
        self.cells[1]['at']=7
        self.reject()

    def test_extra(self):
        self.text+='图10'
        self.reject()

    def test_id(self):
        self.line['id']='图2'
        self.reject()

    def test_missing(self):
        self.cfg['refs'].pop()
        self.reject()

    def test_receipt_binding(self):
        r=self.cfg['receipt']=dict(task='test',revision='old',detail='生成成功')
        self.reject()
        r['revision']=self.cfg['revision']
        self.assertFalse(inspect(self.cfg,self.text)['issues'])
        r['detail']='因版权限制失败'
        self.reject()

    def test_route(self):
        self.assertIn('references/kling.md',resolve('kling')['required_refs'])

    def test_integration(self):
        b,p=[json.loads(read('demo-'+name+'.json')) for name in ('brief','plan')]
        t=read('demo-exec.txt')
        self.assertFalse(assess(b,p,t))
        b['platform']='可灵'
        self.assertTrue(assess(b,p,t))
        b['kling']=dict(self.cfg,revision=b['revision'],refs=[])
        self.assertEqual(assess(b,p,t),[])
        b['kling']['seconds']=3
        self.assertTrue(assess(b,p,t))

if __name__=='__main__':
    unittest.main()
