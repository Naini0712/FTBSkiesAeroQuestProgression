import unittest
from scripts.analyze import analyze
from scripts.quest_loader import load_quests
from scripts.team_loader import load_teams
from scripts.progress_loader import load_progress

class AnalysisTests(unittest.TestCase):
    def test_party_not_double_counted(self):
        chapters={'c':{'title':'Chapter'}}
        quests={'q':{'chapter_id':'c'},'r':{'chapter_id':'c'}}
        teams={'p':{'type':'player','name':'Player'},'s':{'type':'player','name':'Solo'},
               't':{'type':'party','name':'Party','owner':'p','ranks':{'p':'owner'}}}
        progress={'p':{'completed':{'q':1}},'t':{'completed':{'q':1704034800000}},'s':{'completed':{}}}
        result=analyze(chapters,quests,teams,progress)
        self.assertEqual([r['id'] for r in result['teams']],['t','s'])
        self.assertEqual(result['teams'][0]['rate'],50)
        self.assertEqual(result['teams'][0]['daily'],{'2024-01-01':1})
    def test_real_data(self):
        chapters,quests=load_quests('data/quests')
        teams=load_teams('data/teams')
        progress=load_progress('data/progress',quests)
        result=analyze(chapters,quests,teams,progress)
        self.assertTrue(result['teams'])
        for row in result['teams']:
            self.assertEqual(sum(c['completed'] for c in row['chapters']),row['completed'])
            self.assertLessEqual(row['completed'],row['total'])
            self.assertEqual(sum(c['total'] for c in row['chapters']),row['total'])
