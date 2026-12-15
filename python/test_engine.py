import unittest
from engine import Engine
class Tests(unittest.TestCase):
    def test_allow(self):
        self.assertEqual(Engine().request('calculate_sum', {'numbers':[2,3]})['result'],5)
    def test_unknown(self):
        self.assertEqual(Engine().request('shell', {})['status'],'blocked')
    def test_invalid(self):
        self.assertEqual(Engine().request('calculate_sum', {'numbers':['bad']})['status'],'blocked')
    def test_approval(self):
        e=Engine(); a={'text':'original'}; r=e.request('write_note',a); a['text']='changed'
        self.assertEqual(e.approve(r['token'])['result'],'original')
        self.assertEqual(e.approve(r['token'])['status'],'blocked')
    def test_shutdown(self):
        e=Engine(); r=e.request('write_note',{'text':'x'}); e.stop()
        self.assertEqual(e.approve(r['token'])['status'],'blocked')
        self.assertEqual(e.request('calculate_sum',{'numbers':[1]})['status'],'blocked')
if __name__=='__main__': unittest.main()
