from delivery import check
import unittest
class Delivery(unittest.TestCase):
    def test_delivery(self):
        s='0–3秒，手握住门把。3–6秒，向后拉门。'
        block='```text\n'+s+'\n```'
        check(block,[s])
        check(block+'\n'+block,[s,s])
        for bad in ['见文件',block.replace('向后拉门','…'),block.replace('3–6秒，向后拉门。',''),block.replace('手握','手\n握'),block+'\n'+block]:
            with self.assertRaises(ValueError):
                check(bad,[s])
        with self.assertRaises(ValueError):
            check(block+'\n'+block,[s+'变',s])
if __name__=='__main__':
    unittest.main()
