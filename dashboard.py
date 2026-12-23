import csv
from html import escape
from pathlib import Path
from string import Template

THRESHOLD = 58
CSV_PATH = Path(__file__).with_name("sensor_log.csv")
REPORT_PATH = Path(__file__).with_name("report.html")


def create_html_report(records, count, average, highest_time, highest_temperature, alerts):
    ordered_records = sorted(records, key=lambda record: record[0])
    chart_rows = []
    table_rows = []
    scale = max([float(THRESHOLD), 1.0] + [temperature for _, temperature in ordered_records])

    for time, temperature in ordered_records:
        safe_time = escape(time)
        is_alert = temperature > THRESHOLD
        bar_class = "bar-fill alert" if is_alert else "bar-fill"
        bar_width = max(0.0, min(100.0, temperature / scale * 100))
        badge = '<span class="alert-tag">경보</span>' if is_alert else '<span class="normal-tag">정상</span>'
        chart_rows.append(
            f'<div class="chart-row">'
            f'<span class="time-label">{safe_time}</span>'
            f'<div class="bar-track" role="img" aria-label="{safe_time} 온도 {temperature:.1f}도">'
            f'<div class="{bar_class}" style="width: {bar_width:.2f}%"></div></div>'
            f'<span class="value-label">{temperature:.1f}°C</span>'
            f'</div>'
        )
        table_rows.append(
            f'<tr><td>{safe_time}</td><td>{temperature:.1f}°C</td><td>{badge}</td></tr>'
        )

    highest_label = (
        f"{highest_temperature:.1f}°C"
        if count else "기록 없음"
    )
    highest_time_label = escape(highest_time) if count else "—"
    chart_html = "\n".join(chart_rows) if chart_rows else '<p class="empty">표시할 온도 기록이 없습니다.</p>'
    table_html = "\n".join(table_rows) if table_rows else '<tr><td colspan="3" class="empty">기록이 없습니다.</td></tr>'

    page = Template("""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>스마트 공장 온도 관제판</title>
  <style>
    :root { color-scheme: light; font-family: "Segoe UI", "Malgun Gothic", sans-serif;
      --blue: #0d9488; --navy: #115e59; --muted: #64748b; --line: #e2e8f0; --red: #dc2626; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #f0fdfa; color: #134e4a; }
    .shell { max-width: 1100px; margin: 0 auto; padding: 42px 24px 72px; }
    .hero { background: linear-gradient(125deg, #115e59, #0d9488);
      color: white; border-radius: 24px; padding: 38px 40px; box-shadow: 0 14px 35px #0f766e20; }
    .eyebrow { font-weight: 700; letter-spacing: .12em; font-size: 12px; opacity: .8; }
    h1 { font-size: clamp(25px, 4vw, 36px); margin: 11px 0; }
    .hero p { margin-bottom: 0; opacity: .85; }
    h2 { font-size: 20px; margin: 0 0 22px; color: var(--navy); }
    .metrics { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px; margin: 24px 0; }
    .metric, .panel { background: #fff; border: 1px solid var(--line);
      border-radius: 18px; box-shadow: 0 5px 22px #115e5910; }
    .metric { padding: 24px 20px; border-top: 4px solid var(--blue); }
    .metric.warning { border-top-color: var(--red); }
    .metric-label { color: var(--muted); font-size: 13px; font-weight: 650; }
    .metric-value { font-size: clamp(29px, 3.6vw, 38px); font-weight: 900; margin: 13px 0 4px; }
    .metric-note { font-size: 12px; color: var(--muted); }
    .panel { margin-top: 24px; padding: 28px; }
    .panel-subtitle { margin: -12px 0 24px; font-size: 13px; color: var(--muted); }
    .legend { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; font-size: 13px; color: var(--muted); }
    .legend i { display: inline-block; width: 10px; height: 10px; margin-right: 6px; border-radius: 3px; background: var(--blue); }
    .legend .alert-color { background: var(--red); }
    .chart-list { display: grid; gap: 17px; margin-top: 27px; }
    .chart-row { display: grid; grid-template-columns: 55px minmax(0, 1fr) 70px;
      gap: 15px; align-items: center; font-size: 13px; }
    .time-label { font-weight: 650; color: var(--navy); }
    .bar-track { background: #ccfbf1; height: 20px; border-radius: 7px; overflow: hidden; }
    .bar-fill { height: 100%; background: linear-gradient(90deg, #5eead4, var(--blue));
      border-radius: 7px; }
    .bar-fill.alert { background: linear-gradient(90deg, #fb7185, var(--red)); }
    .value-label { font-weight: 750; text-align: right; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; text-align: left; }
    th { background: #ccfbf1; color: var(--navy); font-size: 13px; }
    th, td { padding: 15px 18px; border-bottom: 1px solid var(--line); }
    tr:last-child td { border-bottom: 0; }
    td { font-size: 14px; }
    .alert-tag, .normal-tag { display: inline-block; padding: 5px 10px; border-radius: 100px;
      font-size: 12px; font-weight: 700; }
    .alert-tag { background: #fee2e2; color: #b91c1c; }
    .normal-tag { background: #ccfbf1; color: #0f766e; }
    .empty { color: var(--muted); text-align: center; padding: 18px; }
    footer { color: var(--muted); font-size: 12px; margin-top: 22px; text-align: center; }
    @media (max-width: 800px) { .metrics { grid-template-columns: repeat(2, 1fr); } }
    @media (max-width: 520px) {
      .shell { padding: 18px 12px 36px; }
      .hero { padding: 25px 20px; }
      .metrics { gap: 10px; }
      .metric { padding: 17px 13px; }
      .panel { padding: 20px 15px; }
      .chart-row { grid-template-columns: 45px minmax(0, 1fr) 56px; gap: 8px; font-size: 11px; }
      th, td { padding: 12px; }
    }
  </style>
</head>
<body>
  <main class="shell">
    <header class="hero">
      <div class="eyebrow">SMART FACTORY · TEMPERATURE MONITORING</div>
      <h1>스마트 공장 온도 관제판</h1>
      <p>센서 기록을 한눈에 살펴보는 오프라인 대시보드</p>
    </header>
    <section class="metrics" aria-label="온도 기록 요약">
      <article class="metric">
        <div class="metric-label">전체 기록 수</div><div class="metric-value">$count개</div>
        <div class="metric-note">CSV 센서 측정 기록</div>
      </article>
      <article class="metric">
        <div class="metric-label">평균 온도</div><div class="metric-value">$average°C</div>
        <div class="metric-note">모든 기록의 산술평균</div>
      </article>
      <article class="metric">
        <div class="metric-label">가장 높은 온도</div><div class="metric-value">$highest</div>
        <div class="metric-note">측정 시각: $highest_time</div>
      </article>
      <article class="metric warning">
        <div class="metric-label">경보 횟수</div><div class="metric-value">$alerts회</div>
        <div class="metric-note">기준값 $threshold°C 초과</div>
      </article>
    </section>
    <section class="panel" aria-label="시간별 온도 그래프">
      <h2>시간별 온도 그래프</h2>
      <p class="panel-subtitle">시간순 정렬 · 막대 길이는 온도에 비례</p>
      <div class="legend"><span><i></i>정상</span><span><i class="alert-color"></i>경보 ($threshold°C 초과)</span></div>
      <div class="chart-list">$chart_rows</div>
    </section>
    <section class="panel" aria-label="전체 온도 기록 표">
      <h2>전체 온도 기록</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th scope="col">시간</th><th scope="col">온도</th><th scope="col">상태</th></tr></thead>
          <tbody>$table_rows</tbody>
        </table>
      </div>
    </section>
    <footer>sensor_log.csv 기반 · dashboard.py를 다시 실행하면 보고서가 갱신됩니다.</footer>
  </main>
</body>
</html>
""")
    REPORT_PATH.write_text(
        page.substitute(
            count=count,
            average=f"{average:.1f}",
            highest=highest_label,
            highest_time=highest_time_label,
            alerts=alerts,
            threshold=THRESHOLD,
            chart_rows=chart_html,
            table_rows=table_html,
        ),
        encoding="utf-8",
    )


def main():
    with CSV_PATH.open(newline="", encoding="utf-8") as file:
        records = [
            (row["시간"], float(row["온도"]))
            for row in csv.DictReader(file)
        ]

    count = len(records)
    average = sum(temperature for _, temperature in records) / count if count else 0
    highest_time, highest_temperature = max(
        records, key=lambda record: record[1], default=("-", 0)
    )
    alerts = sum(temperature > THRESHOLD for _, temperature in records)

    print("스마트 공장 온도 관제판")
    print(f"전체 기록 수: {count}개")
    print(f"평균 온도: {average:.1f}도")
    print(f"가장 높은 온도: {highest_temperature:.1f}도 ({highest_time})" if count else "가장 높은 온도: 기록 없음")
    print(f"기준값({THRESHOLD}도) 초과 횟수: {alerts}회")

    print()
    print("온도 상황판")
    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar = "■" * max(0, int(temperature - 45))
        warning = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {bar}{warning}")

    create_html_report(records, count, average, highest_time, highest_temperature, alerts)


if __name__ == "__main__":
    main()
