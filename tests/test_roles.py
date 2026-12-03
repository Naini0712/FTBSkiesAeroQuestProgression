import unittest
from scripts.roles import evaluate, requirements, EXCLUDED, TRAVELER, CUTOFF

class RoleTests(unittest.TestCase):
    def test_deadline_and_ratio(self):
        quests = {q:{'chapter_id':TRAVELER} for q in EXCLUDED | {f'q{i}' for i in range(21)}}
        quests.update({q:{'chapter_id':'other'} for q in ('67452E837BE2A6B8','2D0F5BF08D40618C')})
        teams = {'party':{'type':'party','name':'party','owner':'a','ranks':{'a':'owner','b':'member','c':'member'}}, **{p:{'type':'player','name':p} for p in 'abc'}}
        progress = {'party':{'completed':{'67452E837BE2A6B8':CUTOFF-1,'2D0F5BF08D40618C':CUTOFF,**{f'q{i}':CUTOFF-1 for i in range(21)}}}}
        rows = evaluate({TRAVELER:{'title':'travel'},'other':{'title':'other'}},quests,teams,progress,{'a':300,'b':100,'c':101})
        by = {(r['player'],r['role']):r['status'] for r in rows}
        self.assertEqual(by['a','S2A_dragonslayer'],'eligible')
        self.assertEqual(by['b','S2A_dragonslayer'],'excluded')
        self.assertEqual(by['c','S2A_traveler'],'eligible')
        self.assertEqual(by['a','S2A_piña colada'],'quest_incomplete')
        rows = evaluate({TRAVELER:{'title':'travel'},'other':{'title':'other'}},quests,teams,progress,{'a':300})
        self.assertEqual(rows[0]['status'],'pending')
