"""Build the profile's 26-week calendar from a GitHub contributionCalendar JSON object."""
from datetime import date, timedelta
from pathlib import Path
import json
import sys

calendar = json.load(sys.stdin)
counts = {date.fromisoformat(day['date']): day['contributionCount']
          for week in calendar['weeks'] for day in week['contributionDays']}
end = max(counts)
start = end - timedelta(days=25 * 7 + (end.weekday() + 1) % 7)
days = [start + timedelta(days=i) for i in range((end-start).days + 1)]
values = [counts[d] for d in days]
active = []
labels = []
cells = []
colors = ['#303951', '#8f6973', '#d88469', '#f7ab70', '#ffdd92']
for i, (d, count) in enumerate(zip(days, values)):
    x, y = 300 + 24 * (i // 7), 44 + 22 * (i % 7)
    if d.day <= 7 and i % 7 == 0 and i < 175:
        labels.append(f'<text x="{x}" y="31">{d:%b}</text>')
    color = colors[sum(count >= n for n in (1, 2, 4, 8))]
    cells.append(f'<rect x="{x}" y="{y}" width="18" height="17" rx="4" fill="{color}"/>')
    if count:
        active.append((x+9, y+8))
marker = ''
if active:
    positions = active + active[-2:0:-1] + [active[0]]
    coords = ';'.join(f'{x} {y}' for x,y in positions)
    marker = f'''<g class="paw"><animateTransform attributeName="transform" type="translate" values="{coords}" dur="{max(6,len(positions)*0.56):.1f}s" repeatCount="indefinite"/>
    <circle r="14" fill="#fff3da" stroke="#1d2336" stroke-width="2"/><g fill="#412e39"><ellipse cy="3" rx="6" ry="4.6"/><circle cx="-7" cy="-2" r="2"/><circle cx="-2.6" cy="-6" r="2.2"/><circle cx="2.6" cy="-6" r="2.2"/><circle cx="7" cy="-2" r="2"/></g></g>'''
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 220" width="960" height="220">
<title>HatCat33 · {sum(values)} contributions · {start} – {end}</title>
<style>text{{font-family:Consolas,'Liberation Mono',monospace}}@media(prefers-reduced-motion:reduce){{.paw{{display:none}}}}</style>
<rect width="960" height="220" rx="16" fill="#191f32"/>
<text x="37" y="48" font-size="17" letter-spacing="2" fill="#ffbe83">LAST 26 WEEKS</text>
<text x="36" y="112" font-size="58" font-weight="bold" fill="#fff4df">{sum(values)}</text>
<text x="39" y="143" font-size="23" fill="#fff4df">contributions</text>
<text x="39" y="183" font-size="16" fill="#b3bfd3">{start:%b %d} – {end:%b %d, %Y}</text>
<g font-size="16" fill="#bdc9de">{''.join(labels)}</g>
{''.join(cells)}
{marker}
</svg>
'''
Path(__file__).resolve().parents[1].joinpath('assets/activity.svg').write_text(svg, encoding='utf-8')
