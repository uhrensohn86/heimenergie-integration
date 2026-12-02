import importlib.util
from pathlib import Path
import unittest
p = Path(__file__).resolve().parents[1] / 'custom_components' / 'heimenergie' / 'tariff_math.py'
if not p.exists(): p = Path(__file__).with_name('tariff_math.py')
spec = importlib.util.spec_from_file_location('tariff_math', p)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class Tariffs(unittest.TestCase):
    def setUp(self): self.s = {'revision': 0, 'rows': []}
    def add(self, s=None, **kw):
        s = self.s if s is None else s
        args = dict(date_value='2026-01-01', price='0,3084', base='8,74'); args.update(kw)
        return m.mutate_state(s,s['revision'],'add',**args)
    def test_empty_and_add(self):
        self.assertEqual(m.validate_state(self.s),self.s)
        self.assertEqual(self.add()['rows'][0]['price'],'0.3084')
        self.assertEqual(self.s['rows'],[])
    def test_sort_future(self):
        a=self.add(); b=self.add(a,date_value='2027-01-01'); c=self.add(b,date_value='2025-01-01')
        self.assertEqual([r['date'] for r in c['rows']],['2025-01-01','2026-01-01','2027-01-01'])
    def test_duplicates(self):
        with self.assertRaises(ValueError): self.add(self.add())
    def test_revision(self):
        with self.assertRaises(ValueError): m.mutate_state(self.add(),0,'delete',old_date='2026-01-01')
    def test_edit_delete(self):
        a=self.add(); b=m.mutate_state(a,1,'edit',old_date='2026-01-01',date_value='2026-02-01',price='0',base='0')
        self.assertEqual(b['rows'][0]['date'],'2026-02-01')
        self.assertEqual(m.mutate_state(b,2,'delete',old_date='2026-02-01')['rows'],[])
    def test_invalid(self):
        for kw in [dict(price='NaN'),dict(price='-1'),dict(base='1e3'),dict(date_value='2026-02-30'),dict(price='101')]:
            with self.subTest(kw=kw), self.assertRaises(ValueError): self.add(**kw)
    def test_bad_store(self):
        for state in [None,{'revision':True,'rows':[]},{'revision':1,'rows':[{}]}]:
            with self.assertRaises(ValueError): m.validate_state(state)
if __name__=='__main__': unittest.main()
