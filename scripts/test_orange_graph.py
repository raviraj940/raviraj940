import datetime
import re
import json

def gen_activity_graph_orange(days_slice: list, title_label: str = "Contributions") -> str:
    counts = [d["contributionCount"] for d in days_slice]
    max_c = max(counts) if counts and max(counts) > 0 else 5
    # Round y_max up to a multiple of 5 for clean ticks (5, 10, 15, 20, 25, 30)
    y_max = max(5, ((max_c + 4) // 5) * 5)

    W = 860
    H = 240
    LEFT = 52
    RIGHT = W - 20
    BOTTOM = H - 32
    TOP = 25
    CHART_W = RIGHT - LEFT
    CHART_H = BOTTOM - TOP

    N = len(days_slice)
    points = []
    for i, d in enumerate(days_slice):
        x = LEFT + (i / max(1, N - 1)) * CHART_W
        count = d["contributionCount"]
        y = BOTTOM - (count / y_max) * CHART_H
        dt = datetime.date.fromisoformat(d["date"])
        points.append((x, y, count, dt))

    # Cubic Bezier spline
    path_d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(len(points) - 1):
        x0, y0 = points[i][0], points[i][1]
        x1, y1 = points[i+1][0], points[i+1][1]
        dx = (x1 - x0) / 2
        path_d += f" C {x0 + dx:.1f} {y0:.1f}, {x1 - dx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"

    area_d = path_d + f" L {points[-1][0]:.1f} {BOTTOM:.1f} L {points[0][0]:.1f} {BOTTOM:.1f} Z"

    start_date = points[0][3].strftime("%b %d")
    end_date = points[-1][3].strftime("%b %d, %Y")
    total_in_slice = sum(counts)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap');
      text {{ font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif; }}
    </style>
    <linearGradient id="areaGradOrange" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ff9800" stop-opacity="0.38"/>
      <stop offset="50%" stop-color="#ff9800" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#ff9800" stop-opacity="0.02"/>
    </linearGradient>
    <filter id="glowOrange" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="#ff9800" flood-opacity="0.75"/>
    </filter>
  </defs>

  <!-- Background exactly matching screenshot #22272e -->
  <rect width="{W}" height="{H}" rx="10" fill="#22272e" stroke="#373e47" stroke-width="1.2"/>

  <!-- Left Rotated Axis Label 'Contributions' -->
  <text transform="translate(18, {TOP + CHART_H / 2}) rotate(-90)" fill="#ff9800" font-size="11" font-weight="600" text-anchor="middle" letter-spacing="0.5">Contributions</text>

  <!-- Title & Meta (top right subtle info) -->
  <text x="{RIGHT}" y="18" fill="#ff9800" opacity="0.85" font-size="11" text-anchor="end">{start_date} &#x2013; {end_date} &#x2022; {total_in_slice} contributions</text>
'''

    # Y-axis ticks and horizontal dotted grid lines (step of 5)
    tick_step = 5 if y_max <= 25 else (10 if y_max > 40 else 5)
    ticks = list(range(0, y_max + 1, tick_step))
    if ticks[-1] < y_max:
        ticks.append(y_max)

    for val in ticks:
        gy = BOTTOM - (val / y_max) * CHART_H
        # Dotted horizontal line
        svg += f'  <line x1="{LEFT}" y1="{gy:.1f}" x2="{RIGHT}" y2="{gy:.1f}" stroke="#ff9800" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="1.5 3"/>\n'
        # Y tick label
        svg += f'  <text x="{LEFT - 8}" y="{gy + 3.5:.1f}" fill="#ff9800" font-size="10" font-weight="500" text-anchor="end">{val}</text>\n'

    # Vertical dotted grid lines and X-axis day of month labels
    for x, y, count, dt in points:
        day_str = str(dt.day)
        # Vertical dotted line
        svg += f'  <line x1="{x:.1f}" y1="{TOP}" x2="{x:.1f}" y2="{BOTTOM}" stroke="#ff9800" stroke-opacity="0.18" stroke-width="1" stroke-dasharray="1.5 3"/>\n'
        # X day label
        svg += f'  <text x="{x:.1f}" y="{BOTTOM + 14}" fill="#ff9800" font-size="9.5" font-weight="500" text-anchor="middle">{day_str}</text>\n'

    # Area under curve
    svg += f'  <path d="{area_d}" fill="url(#areaGradOrange)"/>\n'

    # Glowing curve line
    svg += f'  <path d="{path_d}" fill="none" stroke="#ff9800" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glowOrange)"/>\n'

    # Data points
    for x, y, count, dt in points:
        date_tip = dt.strftime("%a, %b %d, %Y")
        svg += f'''  <g>
    <title>{date_tip}: {count} contributions</title>
    <circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="#ff9800" stroke="#22272e" stroke-width="1.2"/>
    <circle cx="{x:.1f}" cy="{y:.1f}" r="1.4" fill="#ffffff" opacity="0.85"/>
  </g>\n'''

    svg += '</svg>\n'
    return svg

# Test with actual data
with open("assets/charts/heatmap.svg", "r", encoding="utf-8") as f:
    text = f.read()

titles = re.findall(r"<title>(\d+) contributions? on (\d{4}-\d{2}-\d{2})</title>", text)
days_dict = {}
for c, d in titles:
    days_dict[d] = {"date": d, "contributionCount": int(c)}

all_days = sorted(days_dict.values(), key=lambda x: x["date"])
today = datetime.date(2026, 11, 28)
past_days = [d for d in all_days if datetime.date.fromisoformat(d["date"]) <= today]

# 1. 30-day active rolling window (matching user's screenshot with ~31 days)
rolling_31 = past_days[-31:]
svg_rolling = gen_activity_graph_orange(rolling_31, "30-Day Activity")
with open("assets/charts/daily_activity_graph.svg", "w", encoding="utf-8") as f:
    f.write(svg_rolling)
with open("assets/charts/activity_graph.svg", "w", encoding="utf-8") as f:
    f.write(svg_rolling)

# 2. Month-specific graphs for slidable navigation
months = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
for m in months:
    m_days = [d for d in past_days if d["date"].startswith(m)]
    if m_days:
        m_svg = gen_activity_graph_orange(m_days, m)
        fname = f"assets/charts/activity_graph_{m.replace('-', '_')}.svg"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(m_svg)
        print(f"Generated {fname} with {len(m_days)} days")

print("Done generating orange activity graph SVGs!")
