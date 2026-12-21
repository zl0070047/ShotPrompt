import json
import unittest
from pathlib import Path
from director import brief, render, validate


class PlanTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / 'references/chase45.json'
        self.p = json.loads(path.read_text(encoding='utf-8'))
        self.s = self.p['shots']

    def test_chase(self):
        self.assertEqual(sum(r[3] for r in validate(self.p)), 1080)
        self.assertEqual(len(render(self.p)), 1)
        split = render(self.p, [16, 29])
        self.assertEqual([s.split('秒')[0] for s in split], ['16', '13', '16'])
        self.assertTrue(all('0–' in s and len(s.splitlines()) == 1 for s in split))
        self.assertIn('额心', split[-1])

    def test_brief(self):
        report = brief(self.p)
        self.assertIn('旧街 → 装卸通道', report)
        self.assertIn('灰绿袍角沾灰，半束发 → 炭灰夹克', report)
        self.assertEqual(report.count('### '), len(self.s))

    def test_budget(self):
        self.s[0]['actions'][0][0] = 73
        self.assertRaisesRegex(ValueError, '只有 72', render, self.p)

    def test_prop(self):
        del self.s[1]['out']['gear']
        self.assertRaisesRegex(ValueError, '状态字段', validate, self.p)

    def test_identity(self):
        self.s[-1]['out']['mark'] = '消失'
        self.assertRaisesRegex(ValueError, '固定特征', validate, self.p)

    def test_route(self):
        self.p['links'].pop(0)
        self.assertRaisesRegex(ValueError, '路径', validate, self.p)

    def test_transition(self):
        del self.s[1]['bridge']
        self.assertRaisesRegex(ValueError, '过渡', validate, self.p)

    def test_cut(self):
        for cuts in ([2], [16, 16], [29, 16], [45], [0]):
            self.assertRaises(ValueError, render, self.p, cuts)

    def test_short_limit(self):
        self.assertRaisesRegex(ValueError, '超过上限', render, self.p, [], 100)

    def test_duration(self):
        self.p['seconds'] = 44
        self.assertRaisesRegex(ValueError, '目标', validate, self.p)

    def test_dream(self):
        self.s[0]['out']['pose'] = '醒来'
        self.assertRaisesRegex(ValueError, '首态', validate, self.p)

    def test_shanghai(self):
        self.p['mode'] = 'sequence'
        self.p['initial']['costume'] = '红黑全罩'
        self.s[0]['in']['costume'] = '连帽夹克'
        self.assertRaisesRegex(ValueError, 'costume', validate, self.p)

    def test_modes(self):
        for mode in ('first', 'character', 'sequence'):
            self.p['mode'] = mode
            self.assertTrue(validate(self.p))
        self.p['mode'] = 'unknown'
        self.assertRaises(ValueError, validate, self.p)


if __name__ == '__main__':
    unittest.main()
