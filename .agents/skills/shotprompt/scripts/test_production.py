import unittest, tempfile, argparse
from unittest.mock import patch
from pathlib import Path
import production as p
import route as r

class Cases(unittest.TestCase):
    cue='1\n00:00:00,100 --> 00:00:01,200\n待て。\n等等。'
    def test_geometry(self):
        self.assertEqual(p.geometry(1920,1080)[-1],(240,270,1440,810))
        self.assertEqual(p.geometry(1280,720)[3],(960,0,320,180))
        for dims in [(848,480),(0,0),(16,9)]:
            with self.assertRaises(ValueError): p.geometry(*dims)
    def test_srt(self):
        self.assertEqual(p.read_srt(self.cue,1200)[0][:2],(100,1200))
        for bad in ['',self.cue[:-4],self.cue.replace('01,200','00,100'),self.cue.replace('01,200','60,200'),self.cue+'\n\n2'+self.cue[1:]]:
            with self.assertRaises(ValueError): p.read_srt(bad,3000)
        with self.assertRaises(ValueError): p.read_srt(self.cue,1199)
    def test_offsets(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'clip.srt'
            path.write_text(self.cue,encoding='utf-8')
            a=argparse.Namespace(seconds=30,ass=None,top=[],parts=['0='+str(path),'15='+str(path)],out=Path(d)/'out.srt',tail=1)
            p.captions(a)
            self.assertEqual(p.read_srt(a.out.read_text(),30000)[1][0],15100)
            with self.assertRaises(FileExistsError): p.captions(a)
            a.out=None
            a.tail=14
            with self.assertRaises(ValueError): p.captions(a)
            a.tail=0
            a.parts[1]=a.parts[0]
            with self.assertRaises(ValueError): p.captions(a)
    def test_ass(self):
        cues=p.read_srt(self.cue,1200)
        text=p.make_ass(cues,[1])
        self.assertIn(r'{\pos(960,82)}待て。',text)
        self.assertIn(r'{\pos(960,141)}等等。',text)
        self.assertIn('Style: JP,Hiragino Sans,43,',text)
        self.assertIn('Style: CN,PingFang SC,54,',text)
        self.assertEqual(text.count('Dialogue:'),2)
        win_text=p.make_ass(cues,[],preset='windows')
        self.assertIn('Style: JP,Yu Gothic UI,43,',win_text)
        self.assertIn('Style: CN,Microsoft YaHei,54,',win_text)
        custom_text=p.make_ass(cues,[],preset='linux',font_jp='Source Han Sans JP',font_cn='Source Han Sans SC')
        self.assertIn('Style: JP,Source Han Sans JP,43,',custom_text)
        self.assertIn('Style: CN,Source Han Sans SC,54,',custom_text)
        with self.assertRaises(ValueError): p.make_ass(cues,[],preset='unknown')
        with self.assertRaises(ValueError): p.make_ass(cues,[2])
        with self.assertRaises(ValueError): p.make_ass([(10,100,'{bad}','好')],[])
    def test_video(self):
        a=argparse.Namespace(path='demo',fps='24',seconds=15,silent=False)
        v=dict(codec_type='video',width=848,height=480,duration='15',nb_frames='360',avg_frame_rate='24/1',r_frame_rate='24/1')
        sound=dict(codec_type='audio',duration='15')
        with patch.object(p,'probe',return_value=[v,sound]): p.video(a)
        for bad in [[v],[dict(v,nb_frames='361'),sound],[v,dict(sound,duration='14')],[dict(v,avg_frame_rate='25/1'),sound]]:
            with patch.object(p,'probe',return_value=bad), self.assertRaises(ValueError): p.video(a)
    def test_route(self):
        for task in ('still','mj','video','sequence','review','fx'):
            data=r.resolve(task)
            self.assertTrue(data['required_refs'])
            self.assertTrue(data['gates'])
        with self.assertRaises(ValueError): r.resolve('nonexistent')

if __name__=='__main__': unittest.main()
