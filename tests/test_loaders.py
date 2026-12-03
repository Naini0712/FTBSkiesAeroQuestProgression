import unittest
from scripts.quest_loader import load_quests, clean_title
from scripts.team_loader import load_teams
from scripts.progress_loader import load_progress

class LoaderTests(unittest.TestCase):
    def test_titles(self):
        self.assertEqual(clean_title('&aはじめに&r'), 'はじめに')
    def test_real_data(self):
        chapters, quests = load_quests('data/quests')
        self.assertEqual(len(chapters), 31)
        self.assertEqual(chapters['1C63D973F178FD60']['title'], 'ようこそ')
        self.assertTrue(quests)
        teams = load_teams('data/teams')
        progress = load_progress('data/progress', quests)
        self.assertEqual(sum(t['type']=='party' for t in teams.values()), 16)
        self.assertEqual(len(progress), 34)
        self.assertTrue(all(set(p['completed']) <= set(quests) for p in progress.values()))
        self.assertTrue(any(p['completed'] for p in progress.values()))
