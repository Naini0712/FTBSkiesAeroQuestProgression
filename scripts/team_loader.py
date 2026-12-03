"""Load team metadata without exporting message history."""
from pathlib import Path
from scripts.snbt_parser import load

def normalize_uuid(value):
    return str(value).replace('-', '').lower()

def load_teams(root):
    teams = {}
    for kind in ('player', 'party', 'server'):
        for path in sorted((Path(root) / kind).glob('*.snbt')):
            data = load(path)
            ident = normalize_uuid(data['id'])
            if ident in teams:
                raise ValueError(f'Duplicate team {ident}')
            teams[ident] = {'id': ident, 'type': kind, 'name': data.get('properties', {}).get('ftbteams:display_name', path.stem), 'owner': normalize_uuid(data.get('owner', '')), 'ranks': data.get('ranks', {})}
    return teams
