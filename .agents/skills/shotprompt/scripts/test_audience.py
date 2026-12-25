import unittest
from audience import check
from route import resolve
class Audience(unittest.TestCase):
    def setUp(self):
        self.r=dict(stage='draft',seconds=12,method='文字推演',retelling='去接人却误车',alternative='他在送行',verdict='退回',first_gap=3,repair='补上接人约定',evidence={k:dict(time=i,cue='演练证据') for i,k in enumerate(('who','change','threat','cause','outcome'))})
    def test_rejection_is_valid(self):
        self.assertFalse(check(self.r))
    def test_missing(self):
        del self.r['evidence']['cause']
        self.assertIn('cause',check(self.r))
    def test_time(self):
        self.r['first_gap']=13
        self.assertIn('first_gap',check(self.r))
    def test_source(self):
        self.r['stage']='unknown'
        self.assertTrue(check(self.r))
    def test_scope(self):
        for task in ('video','sequence','director','review'):
            self.assertIn('references/audience.md',resolve(task)['required_refs'])
        self.assertNotIn('references/audience.md',resolve('still')['required_refs'])
if __name__=='__main__':
    unittest.main()
