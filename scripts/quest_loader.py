"""Load quest definitions and localized titles."""
import re
from pathlib import Path
from scripts.snbt_parser import load

def clean_title(value):
    return re.sub(r'(?<!\\)&[0-9a-fk-orz]', '', str(value), flags=re.I).replace('\\&\\', '&')

def load_quests(root):
    root = Path(root)
    ja = load(root / 'lang/ja_jp.snbt')
    en = load(root / 'lang/en_us.snbt')
    def title(kind, ident, fallback):
        key = f'{kind}.{ident}.title'
        return clean_title(ja.get(key) or en.get(key) or fallback)
    chapters, quests = {}, {}
    for path in sorted((root / 'chapters').glob('*.snbt')):
        chapter = load(path)
        cid = chapter['id'].upper()
        if cid in chapters:
            raise ValueError(f'Duplicate chapter {cid}')
        chapters[cid] = {'id': cid, 'title': title('chapter', cid, path.stem), 'filename': path.stem}
        for quest in chapter.get('quests', []):
            qid = quest['id'].upper()
            if qid in quests:
                raise ValueError(f'Duplicate quest {qid}')
            quests[qid] = {'id': qid, 'chapter_id': cid, 'title': title('quest', qid, quest.get('title', qid)), 'tasks': quest.get('tasks', [])}
    return chapters, quests
