"""Draw the profile chart using only public repository counts."""
from collections import Counter
from html import escape
from pathlib import Path


def render(records, root: Path):
    counts = Counter(r['language'] for r in records if r['language'])
    rows = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:5]
    rows.append(('Other', len(records) - sum(n for _, n in rows)))
    colors = ['#ffca16', '#ff854a', '#ec6896', '#ae99ff', '#51d8ee', '#98a4be']
    for tr in (True, False):
        title = 'AÇIK DEPO' if tr else 'PUBLIC REPOS'
        label = 'Ana dile göre' if tr else 'Primary language'
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 232" width="800" height="232">',
               f'<title>{len(records)} {title} · {label}</title>',
               '<rect width="800" height="232" fill="#0a0d1e"/>',
               '<style>text{font-family:Menlo,Consolas,monospace;fill:#fff4cc;font-weight:bold}'
               '@media(prefers-reduced-motion:no-preference){.pulse{animation:led 4s ease-in-out infinite}'
               '@keyframes led{0%,65%,100%{opacity:1}80%{opacity:.45}}}</style>',
               '<path d="M251 30v172" stroke="#302a47" stroke-width="2"/>',
               f'<text x="26" y="98" font-size="86" style="fill:#ffca16">{len(records)}</text>',
               f'<text x="29" y="139" font-size="23" letter-spacing="2">{title}</text>',
               f'<text x="29" y="186" font-size="18" style="fill:#b7b8cf">{label}</text>']
        maximum = max(n for _, n in rows)
        for i, (name, count) in enumerate(rows):
            y = 28 + i * 32
            if tr and name == 'Other':
                name = 'Diğer'
            svg.append(f'<text x="274" y="{y+16}" font-size="22">{escape(name)}</text>')
            blocks = round(26 * count / maximum)
            for j in range(26):
                fill = colors[i] if j < blocks else '#23233b'
                effect = f' class="pulse" style="animation-delay:-{i*.5}s"' if j == blocks - 1 else ''
                svg.append(f'<rect x="{432+j*11}" y="{y}" width="8" height="17" fill="{fill}"{effect}/>')
            svg.append(f'<text x="773" y="{y+16}" text-anchor="end" font-size="22">{count}</text>')
        svg.append('</svg>')
        filename = 'languages.tr.svg' if tr else 'languages.svg'
        (root / 'assets' / 'bananas' / filename).write_text('\n'.join(svg) + '\n')
