from delivery import match_director
import unittest

class Longform(unittest.TestCase):
    def test_detail(self):
        master='【光影】\n檐下有灯。\n\n00—03秒，左脚先落，肩背滞后。\n【约束】右袖有白条。'
        full=''.join(master.splitlines())
        match_director(master,full)
        for piece in ('檐下有灯。','左脚先落，','肩背滞后。','右袖有白条。'):
            with self.assertRaises(ValueError):
                match_director(master,full.replace(piece,''))
        with self.assertRaises(ValueError):
            match_director(master,full.replace('右袖','左袖'))

if __name__=='__main__':
    unittest.main()
