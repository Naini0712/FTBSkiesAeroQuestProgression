"""Aggregate current recorded quest completion by active team."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from scripts.team_loader import normalize_uuid

JST = timezone(timedelta(hours=9))

def analyze(chapters, quests, teams, progress):
    membership = {}
    members = {}
    for ident, team in teams.items():
        if team['type'] != 'party':
            continue
        ids = {normalize_uuid(k) for k,v in team['ranks'].items() if str(v).lower() in ('owner','officer','member')}
        if team['owner']:
            ids.add(team['owner'])
        members[ident] = sorted(ids)
        for player in ids:
            if player in membership and membership[player] != ident:
                raise ValueError(f'Conflicting party membership: {player}')
            membership[player] = ident
    totals = Counter(q['chapter_id'] for q in quests.values())
    rows = []
    def rate(n, d):
        return round(100*n/d, 2) if d else 0.0
    for ident, team in teams.items():
        if team['type'] == 'server' or (team['type'] == 'player' and ident in membership):
            continue
        if team['type'] == 'party' and not members[ident]:
            continue
        record = progress.get(ident)
        completed = record['completed'] if record else {}
        counts = Counter(quests[q]['chapter_id'] for q in completed)
        dates = [datetime.fromtimestamp(t/1000, JST) for t in completed.values() if isinstance(t,(int,float)) and t > 0]
        daily = Counter(d.date().isoformat() for d in dates)
        ids = members.get(ident, [ident])
        rows.append({'id':ident,'name':team['name'],'type':team['type'],
            'members':[{'id':p,'name':teams.get(p,{}).get('name',p)} for p in ids],
            'has_progress':record is not None,'completed':len(completed),'total':len(quests),
            'rate':rate(len(completed),len(quests)),
            'last_completed':max(dates).isoformat() if dates else None,
            'daily':dict(sorted(daily.items())),
            'chapters':[{'id':cid,'title':ch['title'],'completed':counts[cid],'total':totals[cid],'rate':rate(counts[cid],totals[cid])} for cid,ch in chapters.items()]})
    rows.sort(key=lambda r:(-r['completed'],r['name'],r['id']))
    for index,row in enumerate(rows):
        row['rank'] = rows[index-1]['rank'] if index and rows[index-1]['completed']==row['completed'] else index+1
    return {'total_quests':len(quests),'total_chapters':len(chapters),'teams':rows,
            'unmatched_progress':sorted(set(progress)-set(teams))}
