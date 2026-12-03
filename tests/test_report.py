import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
from scripts.report import generate
from scripts.analyze import analyze
from scripts.quest_loader import load_quests
from scripts.team_loader import load_teams
from scripts.progress_loader import load_progress

class ReportTests(unittest.TestCase):
    def test_real_report(self):
        chapters,quests=load_quests('data/quests')
        data=analyze(chapters,quests,load_teams('data/teams'),load_progress('data/progress',quests))
        with tempfile.TemporaryDirectory() as folder:
            generate(data,folder)
            root=Path(folder)
            for name in ('ranking.csv','chapters.csv','members.csv','daily.csv','progress.json','quest_progress.xlsx'):
                self.assertGreater((root/name).stat().st_size,0)
            wb=load_workbook(root/'quest_progress.xlsx')
            self.assertEqual(wb['チームランキング'].max_row,len(data['teams'])+1)
            self.assertEqual(len(wb['ダッシュボード']._charts),2)
            wb.close()
