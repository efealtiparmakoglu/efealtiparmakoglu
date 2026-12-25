#!/usr/bin/env python3
"""Rebuild the project index and language charts from public repositories."""
import argparse
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from languages import render

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/repositories.json'
SNAPSHOT_DATE = DATA.with_suffix('.date')
FEATURED = [
    ('Wavecraft', 'wavecraft', 'Change the sea state and listen to the waves.'),
    ('Linkage Studio', 'linkage-studio', 'Build a walking mechanism in Blender.'),
    ('Silicon Cinema', 'silicon-cinema', 'Run a program on a simulated 32-bit CPU.'),
    ('LZF', 'lzf', 'Compress and restore a file with a Rust CLI.'),
    ('Gargantua', 'gargantua-cinema', 'Trace the path of light around a black hole.'),
    ('Blender JSON Cinema', 'blender-json-cinema', 'Turn scene parameters into a rendered landscape.'),
]


def fetch(owner):
    pages = json.loads(subprocess.check_output([
        'gh', 'api', '--paginate', '--slurp',
        f'users/{owner}/repos?type=owner&per_page=100',
    ], text=True))
    records = []
    for page in pages:
        for repo in page:
            if repo['visibility'] != 'public' or repo['owner']['login'].lower() != owner.lower():
                continue
            records.append({
                'name': repo['name'], 'url': repo['html_url'],
                'description': repo['description'], 'language': repo['language'],
                'topics': repo['topics'],
            })
    return sorted(records, key=lambda r: r['name'])


def catalog(owner, records, snapshot_date):
    groups = defaultdict(list)
    by_name = {}
    for repo in records:
        name = repo['name']
        if repo['url'] != f'https://github.com/{owner}/{name}' or name in by_name:
            raise ValueError(f'Unexpected repository URL or duplicate name: {name}')
        by_name[name] = repo
        groups[repo['language'] or 'Other'].append(repo)
    if not by_name:
        raise ValueError('Refusing to replace the catalog with an empty result')
    lines = [
        '# Projects · Projeler', '',
        f'[← Profile / Profil](https://github.com/{owner}) · '
        '[Gallery / Galeri](docs/cinema-gallery.md) · '
        '[Wavecraft ↗](https://efealtiparmakoglu.github.io/wavecraft/)', '',
        '## Selected projects · Seçkiler', '',
        '| Project | What to try |', '| --- | --- |',
    ]
    for label, name, description in FEATURED:
        if name in by_name:
            lines.append(f"| [{label}]({by_name[name]['url']}) | {description} |")
    lines += ['', '## Browse by language · Dile göre göz at', '',
              f'**{len(records)} public repositories** · {snapshot_date.isoformat()}', '']
    for lang, repos in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        lines += ['<details>', f'<summary><b>{lang}</b> · {len(repos)}</summary>', '']
        for repo in sorted(repos, key=lambda r: r['name'].lower()):
            desc = (repo['description'] or '—').replace('|', r'\|').replace('\n', ' ')
            lines.append(f"- **[{repo['name']}]({repo['url']})** · {desc}")
        lines += ['', '</details>', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Read current public metadata using gh')
    args = parser.parse_args()
    records = json.loads(DATA.read_text())
    owner = urlsplit(records[0]['url']).path.strip('/').split('/')[0]
    if args.refresh:
        records = fetch(owner)
        snapshot_date = date.today()
    else:
        snapshot_date = date.fromisoformat(SNAPSHOT_DATE.read_text().strip())
    markdown = catalog(owner, records, snapshot_date)
    render(records, ROOT)
    if args.refresh:
        DATA.write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
        SNAPSHOT_DATE.write_text(snapshot_date.isoformat() + '\n')
    (ROOT / 'PROJECTS.md').write_text(markdown)
    print(f'Rendered {len(records)} public repositories.')


if __name__ == '__main__':
    main()
