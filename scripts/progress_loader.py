"""Read recorded progress; only known quest IDs count as completed quests."""
from pathlib import Path
from scripts.snbt_parser import load
from scripts.team_loader import normalize_uuid

def load_progress(root, quests):
    result = {}
    for path in sorted(Path(root).glob('*.snbt')):
        data = load(path)
        ident = normalize_uuid(data['uuid'])
        if ident in result:
            raise ValueError(f'Duplicate progress {ident}')
        completed = {key.upper(): value for key, value in data.get('completed', {}).items() if key.upper() in quests}
        result[ident] = {'id': ident, 'name': data.get('name', ident), 'completed': completed}
    return result
