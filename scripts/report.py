"""Generate Excel, CSV and JSON reports from a server snapshot."""
import csv
import json
import argparse
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from scripts.quest_loader import load_quests
from scripts.team_loader import load_teams
from scripts.progress_loader import load_progress
from scripts.analyze import analyze

def safe(value):
    if isinstance(value,str) and value.startswith(('=','+','-','@')):
        return "'"+value
    return value

def generate(data, output):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    rows=data['teams']
    tables={
        'チームランキング':(['順位','チーム','種別','達成数','総数','クリア率','最終達成日時','進捗データ'],[[r['rank'],r['name'],r['type'],r['completed'],r['total'],r['rate']/100,r['last_completed'],r['has_progress']] for r in rows]),
        'チャプター別進捗':(['チーム','チャプター','達成数','総数','クリア率'],[[r['name'],c['title'],c['completed'],c['total'],c['rate']/100] for r in rows for c in r['chapters']]),
        'メンバー一覧':(['チーム','メンバー','チームID'],[[r['name'],m['name'],r['id']] for r in rows for m in r['members']]),
        '日別進捗':(['日付(JST)','チーム','達成数'],[[d,r['name'],n] for r in rows for d,n in r['daily'].items()])
    }
    wb=Workbook()
    dash=wb.active
    dash.title='ダッシュボード'
    dash.append(['項目','値'])
    for label,value in [('総クエスト数',data['total_quests']),('チャプター数',data['total_chapters']),('集計対象チーム数',len(rows)),('未対応進捗ID数',len(data['unmatched_progress']))]:
        dash.append([label,value])
    for (name,(headers,values)),filename in zip(tables.items(),['ranking','chapters','members','daily']):
        ws=wb.create_sheet(name)
        ws.append(headers)
        for row in values:
            ws.append([safe(v) for v in row])
        ws.auto_filter.ref=ws.dimensions
        if 'クリア率' in headers:
            for cells in ws.iter_rows(min_row=2,min_col=headers.index('クリア率')+1,max_col=headers.index('クリア率')+1):
                cells[0].number_format='0.00%'
        with (output/(filename+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(headers)
            writer.writerows([[safe(v) for v in row] for row in values])
    if rows:
        rank=wb['チームランキング']
        chart=BarChart()
        chart.type='bar'
        chart.title='チーム別クリア率（上位20）'
        chart.add_data(Reference(rank,min_col=6,min_row=1,max_row=min(len(rows),20)+1),titles_from_data=True)
        chart.set_categories(Reference(rank,min_col=2,min_row=2,max_row=min(len(rows),20)+1))
        chart.x_axis.numFmt='0%'
        chart.height=12
        chart.width=24
        dash.add_chart(chart,'D2')
    dates=sorted({d for r in rows for d in r['daily']})
    trend=wb.create_sheet('日別推移')
    trend.append(['日付(JST)','全チーム達成数'])
    for d in dates:
        trend.append([d,sum(r['daily'].get(d,0) for r in rows)])
    if dates:
        chart=LineChart()
        chart.title='日別クエスト達成数'
        chart.add_data(Reference(trend,min_col=2,min_row=1,max_row=len(dates)+1),titles_from_data=True)
        chart.set_categories(Reference(trend,min_col=1,min_row=2,max_row=len(dates)+1))
        chart.width=24
        dash.add_chart(chart,'D26')
    for ws in wb:
        ws.freeze_panes='A2'
        for cell in ws[1]:
            cell.font=Font(bold=True,color='FFFFFF')
            cell.fill=PatternFill('solid',fgColor='17365D')
        for col in ws.columns:
            ws.column_dimensions[get_column_letter(col[0].column)].width=min(55,max(14,max(len(str(c.value or '')) for c in col)*1.5+2))
    wb.save(output/'quest_progress.xlsx')
    (output/'progress.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',default='data')
    p.add_argument('--output',default='reports')
    args=p.parse_args()
    root=Path(args.data)
    chapters,quests=load_quests(root/'quests')
    teams=load_teams(root/'teams')
    progress=load_progress(root/'progress',quests)
    generate(analyze(chapters,quests,teams,progress),args.output)

if __name__=='__main__':
    main()
