import json
import re

with open("assets/charts/heatmap.svg", "r", encoding="utf-8") as f:
    text = f.read()

titles = re.findall(r"<title>(\d+) contributions? on (\d{4}-\d{2}-\d{2})</title>", text)
days_dict = {}
for c, d in titles:
    days_dict[d] = {"date": d, "count": int(c)}

all_days = sorted(days_dict.values(), key=lambda x: x["date"])
data_json = json.dumps(all_days)

html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Ravi Raj &bull; Interactive Activity Graph Explorer</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    body {
      background: #0d1117;
      color: #e6edf3;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
      padding: 30px 20px;
    }
    .header {
      text-align: center;
      margin-bottom: 25px;
    }
    .header h1 {
      font-size: 26px;
      font-weight: 700;
      color: #ff9800;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
    }
    .header p {
      color: #8b949e;
      font-size: 14px;
      margin-top: 6px;
    }
    .container {
      max-width: 940px;
      width: 100%;
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 12px 32px rgba(0,0,0,0.45);
    }
    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 18px;
      padding-bottom: 16px;
      border-bottom: 1px solid #21262d;
    }
    .month-pills {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn {
      background: #21262d;
      border: 1px solid #363c44;
      color: #e6edf3;
      padding: 7px 14px;
      font-size: 13px;
      font-weight: 600;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .btn:hover {
      background: #30363d;
      border-color: #ff9800;
      color: #ff9800;
    }
    .btn.active {
      background: #ff9800;
      border-color: #ff9800;
      color: #161b22;
      font-weight: 700;
    }
    .slider-box {
      margin: 18px 0;
      background: #22272e;
      border: 1px solid #373e47;
      border-radius: 10px;
      padding: 14px 18px;
    }
    .slider-header {
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      margin-bottom: 8px;
      color: #ff9800;
      font-weight: 600;
    }
    input[type=range] {
      -webkit-appearance: none;
      width: 100%;
      height: 8px;
      border-radius: 4px;
      background: #373e47;
      outline: none;
    }
    input[type=range]::-webkit-slider-thumb {
      -webkit-appearance: none;
      appearance: none;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: #ff9800;
      cursor: pointer;
      box-shadow: 0 0 10px rgba(255,152,0,0.8);
      border: 2px solid #ffffff;
      transition: transform 0.1s;
    }
    input[type=range]::-webkit-slider-thumb:hover {
      transform: scale(1.15);
    }
    .chart-wrapper {
      position: relative;
      width: 100%;
      background: #22272e;
      border: 1px solid #373e47;
      border-radius: 12px;
      overflow: hidden;
      margin-top: 10px;
    }
    svg {
      width: 100%;
      height: auto;
      display: block;
    }
    .stats-footer {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-top: 20px;
    }
    .stat-card {
      background: #22272e;
      border: 1px solid #373e47;
      border-radius: 10px;
      padding: 12px 16px;
      text-align: center;
    }
    .stat-card .val {
      font-size: 22px;
      font-weight: 700;
      color: #ff9800;
    }
    .stat-card .lbl {
      font-size: 12px;
      color: #8b949e;
      margin-top: 4px;
    }
    .footer-link {
      margin-top: 24px;
      text-align: center;
    }
    .footer-link a {
      color: #ff9800;
      text-decoration: none;
      font-size: 14px;
      font-weight: 600;
    }
    .footer-link a:hover {
      text-decoration: underline;
    }
  </style>
</head>
<body>

  <div class="header">
    <h1>📈 GitHub Contribution Activity Explorer</h1>
    <p>Slidable, Interactive Day-Wise Contribution Visualizer &bull; @raviraj940</p>
  </div>

  <div class="container">
    <div class="controls">
      <div class="month-pills">
        <button class="btn" onclick="navMonth('prev')">◀ Prev Month</button>
        <button class="btn" onclick="selectMonth('2026-07')">Jul '26</button>
        <button class="btn" onclick="selectMonth('2026-08')">Aug '26</button>
        <button class="btn" onclick="selectMonth('2026-09')">Sep '26</button>
        <button class="btn" onclick="selectMonth('2026-10')">Oct '26</button>
        <button class="btn" onclick="selectMonth('2026-11')">Nov '26</button>
        <button class="btn active" id="btnRolling" onclick="selectRolling()">🔥 Active 30 Days</button>
        <button class="btn" onclick="navMonth('next')">Next Month ▶</button>
      </div>
      <div>
        <a href="https://github.com/raviraj940" class="btn" target="_blank">View GitHub Profile ↗</a>
      </div>
    </div>

    <div class="slider-box">
      <div class="slider-header">
        <span>↔ Drag Slider to Slide Window Across Year</span>
        <span id="sliderRangeLabel">Oct 30 – Nov 28, 2026</span>
      </div>
      <input type="range" id="timeSlider" min="0" max="100" value="100" oninput="onSlide(this.value)">
    </div>

    <div class="chart-wrapper" id="chartContainer">
      <!-- SVG dynamically injected here -->
    </div>

    <div class="stats-footer">
      <div class="stat-card">
        <div class="val" id="statTotal">70</div>
        <div class="lbl">Contributions in View</div>
      </div>
      <div class="stat-card">
        <div class="val" id="statActive">14</div>
        <div class="lbl">Active Coding Days</div>
      </div>
      <div class="stat-card">
        <div class="val" id="statPeak">11</div>
        <div class="lbl">Peak Day Velocity</div>
      </div>
      <div class="stat-card">
        <div class="val" id="statDailyAvg">2.3</div>
        <div class="lbl">Daily Average</div>
      </div>
    </div>
  </div>

  <div class="footer-link">
    <a href="https://github.com/raviraj940">&larr; Back to Ravi Raj's GitHub Profile</a>
  </div>

  <script>
    const ALL_DAYS = __DATA_JSON__;
    const WINDOW_SIZE = 31;
    const maxIdx = Math.max(0, ALL_DAYS.length - WINDOW_SIZE);

    const slider = document.getElementById('timeSlider');
    slider.max = maxIdx;
    slider.value = maxIdx;

    const monthStarts = {
      '2026-07': ALL_DAYS.findIndex(d => d.date.startsWith('2026-07')),
      '2026-08': ALL_DAYS.findIndex(d => d.date.startsWith('2026-08')),
      '2026-09': ALL_DAYS.findIndex(d => d.date.startsWith('2026-09')),
      '2026-10': ALL_DAYS.findIndex(d => d.date.startsWith('2026-10')),
      '2026-11': ALL_DAYS.findIndex(d => d.date.startsWith('2026-11'))
    };

    function renderSlice(startIndex, size) {
      if (!size) size = WINDOW_SIZE;
      const start = Math.max(0, Math.min(startIndex, ALL_DAYS.length - 2));
      const end = Math.min(ALL_DAYS.length, start + size);
      const slice = ALL_DAYS.slice(start, end);

      const counts = slice.map(d => d.count);
      const total = counts.reduce((a, b) => a + b, 0);
      const activeDays = counts.filter(c => c > 0).length;
      const peak = Math.max(0, ...counts);
      const avg = (total / Math.max(1, slice.length)).toFixed(1);

      document.getElementById('statTotal').innerText = total;
      document.getElementById('statActive').innerText = activeDays + '/' + slice.length;
      document.getElementById('statPeak').innerText = peak;
      document.getElementById('statDailyAvg').innerText = avg;

      const dStart = slice[0].date;
      const dEnd = slice[slice.length - 1].date;
      document.getElementById('sliderRangeLabel').innerText = dStart + ' to ' + dEnd;

      // Render SVG
      const W = 860;
      const H = 240;
      const LEFT = 52;
      const RIGHT = W - 20;
      const BOTTOM = H - 32;
      const TOP = 25;
      const CHART_W = RIGHT - LEFT;
      const CHART_H = BOTTOM - TOP;

      const max_c = Math.max(5, peak);
      const y_max = Math.max(5, Math.ceil(max_c / 5) * 5);
      const N = slice.length;

      const points = slice.map((d, i) => {
        const x = LEFT + (i / Math.max(1, N - 1)) * CHART_W;
        const y = BOTTOM - (d.count / y_max) * CHART_H;
        const day = parseInt(d.date.split('-')[2], 10);
        return { x: x, y: y, count: d.count, date: d.date, day: day };
      });

      let pathD = 'M ' + points[0].x.toFixed(1) + ' ' + points[0].y.toFixed(1);
      for (let i = 0; i < points.length - 1; i++) {
        const p0 = points[i];
        const p1 = points[i+1];
        const dx = (p1.x - p0.x) / 2;
        pathD += ' C ' + (p0.x + dx).toFixed(1) + ' ' + p0.y.toFixed(1) + ', ' + (p1.x - dx).toFixed(1) + ' ' + p1.y.toFixed(1) + ', ' + p1.x.toFixed(1) + ' ' + p1.y.toFixed(1);
      }
      const areaD = pathD + ' L ' + points[points.length - 1].x.toFixed(1) + ' ' + BOTTOM.toFixed(1) + ' L ' + points[0].x.toFixed(1) + ' ' + BOTTOM.toFixed(1) + ' Z';

      let ticks = [0, 5, 10, 15, 20, 25, 30].filter(t => t <= y_max);
      if (!ticks.includes(y_max)) ticks.push(y_max);

      let gridSvg = '';
      ticks.forEach(val => {
        const gy = BOTTOM - (val / y_max) * CHART_H;
        gridSvg += '<line x1="' + LEFT + '" y1="' + gy.toFixed(1) + '" x2="' + RIGHT + '" y2="' + gy.toFixed(1) + '" stroke="#ff9800" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="1.5 3"/>';
        gridSvg += '<text x="' + (LEFT - 8) + '" y="' + (gy + 3.5).toFixed(1) + '" fill="#ff9800" font-size="10" font-weight="500" text-anchor="end">' + val + '</text>';
      });

      let xGridSvg = '';
      points.forEach(p => {
        xGridSvg += '<line x1="' + p.x.toFixed(1) + '" y1="' + TOP + '" x2="' + p.x.toFixed(1) + '" y2="' + BOTTOM + '" stroke="#ff9800" stroke-opacity="0.18" stroke-width="1" stroke-dasharray="1.5 3"/>';
        xGridSvg += '<text x="' + p.x.toFixed(1) + '" y="' + (BOTTOM + 14) + '" fill="#ff9800" font-size="9.5" font-weight="500" text-anchor="middle">' + p.day + '</text>';
      });

      let pointsSvg = '';
      points.forEach(p => {
        pointsSvg += '<g>' +
          '<title>' + p.date + ': ' + p.count + ' contributions</title>' +
          '<circle cx="' + p.x.toFixed(1) + '" cy="' + p.y.toFixed(1) + '" r="3.8" fill="#ff9800" stroke="#22272e" stroke-width="1.2"/>' +
          '<circle cx="' + p.x.toFixed(1) + '" cy="' + p.y.toFixed(1) + '" r="1.4" fill="#ffffff" opacity="0.85"/>' +
        '</g>';
      });

      const svgHtml = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '">' +
        '<defs>' +
          '<linearGradient id="areaGradOrange" x1="0" y1="0" x2="0" y2="1">' +
            '<stop offset="0%" stop-color="#ff9800" stop-opacity="0.38"/>' +
            '<stop offset="50%" stop-color="#ff9800" stop-opacity="0.14"/>' +
            '<stop offset="100%" stop-color="#ff9800" stop-opacity="0.02"/>' +
          '</linearGradient>' +
          '<filter id="glowOrange" x="-20%" y="-20%" width="140%" height="140%">' +
            '<feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="#ff9800" flood-opacity="0.75"/>' +
          '</filter>' +
        '</defs>' +
        '<rect width="' + W + '" height="' + H + '" rx="10" fill="#22272e" stroke="#373e47" stroke-width="1.2"/>' +
        '<text transform="translate(18, ' + (TOP + CHART_H / 2) + ') rotate(-90)" fill="#ff9800" font-size="11" font-weight="600" text-anchor="middle" letter-spacing="0.5">Contributions</text>' +
        '<text x="' + RIGHT + '" y="18" fill="#ff9800" opacity="0.85" font-size="11" text-anchor="end">' + dStart + ' &ndash; ' + dEnd + ' &bull; ' + total + ' contributions</text>' +
        gridSvg +
        xGridSvg +
        '<path d="' + areaD + '" fill="url(#areaGradOrange)"/>' +
        '<path d="' + pathD + '" fill="none" stroke="#ff9800" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glowOrange)"/>' +
        pointsSvg +
      '</svg>';

      document.getElementById('chartContainer').innerHTML = svgHtml;
    }

    function onSlide(val) {
      clearActiveButtons();
      renderSlice(parseInt(val, 10));
    }

    function selectMonth(m) {
      clearActiveButtons();
      const idx = monthStarts[m];
      if (idx !== undefined && idx >= 0) {
        slider.value = idx;
        renderSlice(idx, 31);
      }
    }

    function selectRolling() {
      clearActiveButtons();
      document.getElementById('btnRolling').classList.add('active');
      slider.value = maxIdx;
      renderSlice(maxIdx, WINDOW_SIZE);
    }

    function navMonth(dir) {
      clearActiveButtons();
      let cur = parseInt(slider.value, 10);
      cur = dir === 'prev' ? Math.max(0, cur - 30) : Math.min(maxIdx, cur + 30);
      slider.value = cur;
      renderSlice(cur);
    }

    function clearActiveButtons() {
      document.querySelectorAll('.month-pills .btn').forEach(b => b.classList.remove('active'));
    }

    // Initial render
    renderSlice(maxIdx, WINDOW_SIZE);
  </script>
</body>
</html>
'''

full_html = html_template.replace("__DATA_JSON__", data_json)
with open("assets/charts/activity-graph.html", "w", encoding="utf-8") as f:
    f.write(full_html)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(full_html)

print("Generated interactive slidable activity-graph.html and index.html!")
