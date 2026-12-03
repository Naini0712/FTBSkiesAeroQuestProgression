"""Evaluate historical quest completion with current membership and playtime."""
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from scripts.team_loader import normalize_uuid
from scripts.analyze import analyze

CUTOFF = int(datetime(2026, 10, 26, tzinfo=timezone(timedelta(hours=9))).timestamp()*1000)
TRAVELER = '24B8C5083DAC9280'
EXCLUDED = set('1ADE323F448DCF12 7F2A004DF03F6BEC 007707B4F0DAD692 0219C9D8447C8936 408AB6B9AEFBC23D 0566053CCA772771 0F7F7C7ABF851D84 59968CB3EFFC440D 7DE9A4C7979AC1FA 669DCBD04E5C4D5E 53FBBFC675F1FE7F 214D210F200CD11F 54B7D149B45635F4 3A43CCB33A024711 575A111D4418BFB6 31FBB4478F32B054 6D28E1AFBB33C43E'.split())

def load_playtimes(root):
    result = {}
    for path in Path(root).glob('*.json'):
        value = json.loads(path.read_text()).get('stats', {}).get('minecraft:custom', {}).get('minecraft:play_time')
        if type(value) is int and value >= 0:
            result[normalize_uuid(path.stem)] = value
    return result

def requirements(quests):
    travel = {q for q,v in quests.items() if v['chapter_id'] == TRAVELER}
    if not EXCLUDED <= travel or len(travel - EXCLUDED) != 21:
        raise ValueError('Traveler quest definitions changed; review role rules')
    rules = {'S2A_dragonslayer': {'67452E837BE2A6B8'}, 'S2A_traveler': travel - EXCLUDED, 'S2A_piña colada': {'2D0F5BF08D40618C'}}
    if any(not ids <= quests.keys() for ids in rules.values()):
        raise ValueError('Missing required quest')
    return rules

def evaluate(chapters, quests, teams, progress, playtimes):
    rules = requirements(quests)
    rows = []
    for team in analyze(chapters, quests, teams, progress)['teams']:
        members = team['members']
        times = [playtimes.get(p['id']) for p in members]
        maximum = max((t for t in times if t is not None), default=0)
        unknown = any(t is None for t in times) or maximum == 0
        completed = progress.get(team['id'], {}).get('completed', {})
        for p,t in zip(members,times):
            eligible = None if unknown else t*3 > maximum
            for role,ids in rules.items():
                valid = {q for q in ids if type(completed.get(q)) is int and 0 < completed[q] < CUTOFF}
                met = valid == ids
                rows.append({'player':p['name'],'player_id':p['id'],'team':team['name'],'playtime_ticks':t,'max_ticks':maximum,'eligible':eligible,'role':role,'required':len(ids),'completed_in_time':len(valid),'missing':sorted(ids-valid),'completed_at_ms':max(completed[q] for q in ids) if met else None,'status':'eligible' if met and eligible is True else 'pending' if met and eligible is None else 'excluded' if met else 'quest_incomplete'})
    return rows
