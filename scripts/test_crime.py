"""Independent unit/regression checks on the generated municipal crime outcomes."""
import csv
from decimal import Decimal as D
from pathlib import Path
import unittest
R=Path(__file__).resolve().parents[1]
def records(name,base='data/clean'):
    with (R/base/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
class CrimeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wide={(r['city'],int(r['year'])):r for r in records('crime_service_year.csv')}
    def test_keys(self):
        self.assertEqual(set(self.wide),{(c,y) for c in ('Edmonton','Calgary','Alberta') for y in range(1998,2026)})
    def test_count_partition_and_rates(self):
        for key,r in self.wide.items():
            self.assertEqual(int(r['nonviolent_count']),int(r['property_count'])+int(r['other_count']))
            self.assertEqual(int(r['total_count']),int(r['violent_count'])+int(r['nonviolent_count']))
            self.assertLessEqual(int(r['robbery_count']),int(r['violent_count']))
            for field in ('violent','nonviolent','robbery','other','property','total'):
                self.assertLessEqual(abs(D(r[field+'_count'])*100000/D(r['population'])-D(r[field+'_rate'])),D('.005001'))
    def test_official_city_population_2025(self):
        # City of Edmonton Annual Report (2025), p.145; City Council comparative ward budget, p.6, for Calgary.
        self.assertEqual(int(self.wide[('Edmonton',2025)]['population']),1238295)
        self.assertEqual(int(self.wide[('Calgary',2025)]['population']),1612834)
    def test_eps_crosscheck_2024_to_2025(self):
        # EPS July 29, 2026, independently reports violent rate -2.5%, VCSI +3.2%, NVCSI -11.0%.
        a=self.wide['Edmonton',2024]; b=self.wide['Edmonton',2025]
        for k,target in [('violent_rate','-2.5'),('violent_csi','3.2'),('nonviolent_csi','-11.0')]:
            self.assertEqual(((D(b[k])/D(a[k])-1)*100).quantize(D('.1')),D(target))
    def test_partitions_of_violent(self):
        cc={}
        for r in records('crime_violent_composition.csv'):
            key=(r['city'],int(r['year'])); grp=cc.setdefault(key,{})
            self.assertNotIn(r['ucr_code'],grp)
            grp[r['ucr_code']]=int(r['count'])
        self.assertEqual(len(cc),21)
        for (c,y),grp in cc.items():
            self.assertEqual(len(grp),23)
            self.assertEqual(sum(grp.values()),int(self.wide[c,y]['violent_count']))
    def test_population_inference_precision(self):
        audit=records('population_rounding_audit.csv','data/metadata/crime')
        for r in audit:
            self.assertLessEqual(int(r['compatible_integer_populations']),3)
            if r['city']=='Edmonton':self.assertEqual(r['min_compatible'],r['max_compatible'])
    def test_no_false_shoplifting_history(self):
        for r in records('crime_selected_offences.csv'):
            if r['ucr_code']=='2143' and int(r['year'])<2009:
                self.assertIn('2008',r['comparability_note'])
if __name__=='__main__': unittest.main()
