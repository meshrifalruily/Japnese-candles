from __future__ import annotations

from dataclasses import asdict

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from saudi_stock_trader.data.symbols import DEFAULT_EXTERNAL_UNIVERSE, get_full_tasi_universe
from saudi_stock_trader.services.backtester import Backtester
from saudi_stock_trader.services.intraday_scanner import IntradayScanner
from saudi_stock_trader.services.scanner import SaudiStockScanner

app = FastAPI(
    title="ماسح فرص تاسي",
    description="أداة تحليلية تعليمية لفحص فرص التداول المتأرجح في السوق السعودي الرئيسي.",
    version="0.1.0",
)


@app.get("/")
def root() -> HTMLResponse:
    return HTMLResponse(DASHBOARD_HTML)


@app.get("/intraday")
def intraday_dashboard() -> HTMLResponse:
    return HTMLResponse(INTRADAY_DASHBOARD_HTML)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/universe")
def universe() -> dict:
    symbols = get_full_tasi_universe()
    source = "Stock market analysis/data/tasi_universe.csv"
    if not DEFAULT_EXTERNAL_UNIVERSE.exists():
        source = "قائمة احتياطية داخلية"
    return {
        "market": "السوق السعودي الرئيسي TASI",
        "excluded": "تم استبعاد نمو عبر رموز 95xx و 96xx",
        "count": len(symbols),
        "source": source,
        "symbols": list(symbols.keys()),
    }


@app.get("/scan")
def scan(
    limit: int | None = Query(default=None, ge=1, le=500),
    include_rejected: bool = False,
) -> dict:
    scanner = SaudiStockScanner()
    results = scanner.scan(limit=limit, include_rejected=include_rejected)
    return {
        "disclaimer": "مخرجات تحليلية تعليمية فقط، وليست توصية مالية.",
        "count": len(results),
        "skipped_unavailable": scanner.skipped_symbols_count(),
        "results": results.to_dict(orient="records"),
    }


@app.get("/intraday-data")
def intraday_data(
    interval: str = Query(default="15m", pattern="^(15m|30m|60m)$"),
    limit: int | None = Query(default=80, ge=1, le=500),
    include_rejected: bool = False,
) -> dict:
    scanner = IntradayScanner()
    results = scanner.scan(
        interval=interval,
        limit=limit,
        include_rejected=include_rejected,
    )
    return {
        "disclaimer": "مخرجات تحليلية تعليمية أثناء الجلسة فقط، وليست توصية مالية.",
        "interval": interval,
        "count": len(results),
        "skipped_unavailable": scanner.skipped_symbols_count(),
        "results": results.to_dict(orient="records"),
    }


@app.get("/backtest")
def backtest(limit: int = Query(default=40, ge=1, le=300)) -> dict:
    summary = Backtester().run(limit=limit)
    return asdict(summary)


DASHBOARD_HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ماسح فرص تاسي</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --surface: #ffffff;
      --surface-2: #eef3f1;
      --text: #17211d;
      --muted: #64706b;
      --line: #d9e0dd;
      --green: #16745c;
      --green-2: #dff3ec;
      --amber: #9b6500;
      --amber-2: #fff0cc;
      --red: #b53636;
      --red-2: #ffe0e0;
      --blue: #245c9f;
      --shadow: 0 14px 34px rgba(24, 35, 31, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: "Segoe UI", Tahoma, Arial, sans-serif;
      font-size: 15px;
    }
    header {
      background: var(--surface);
      border-bottom: 1px solid var(--line);
      padding: 18px 24px;
      position: sticky;
      top: 0;
      z-index: 10;
    }
    .topbar {
      align-items: center;
      display: flex;
      gap: 18px;
      justify-content: space-between;
      margin: 0 auto;
      max-width: 1320px;
    }
    h1 {
      font-size: 22px;
      line-height: 1.2;
      margin: 0;
    }
    .subtitle {
      color: var(--muted);
      margin-top: 4px;
      font-size: 13px;
    }
    main {
      margin: 0 auto;
      max-width: 1320px;
      padding: 22px 24px 42px;
    }
    .toolbar {
      align-items: end;
      display: grid;
      gap: 14px;
      grid-template-columns: 160px 170px 1fr auto auto;
      margin-bottom: 18px;
    }
    label {
      color: var(--muted);
      display: grid;
      font-size: 12px;
      gap: 7px;
    }
    input[type="number"] {
      border: 1px solid var(--line);
      border-radius: 8px;
      color: var(--text);
      font: inherit;
      min-height: 40px;
      padding: 8px 10px;
      width: 100%;
    }
    .toggle {
      align-items: center;
      display: flex;
      gap: 9px;
      min-height: 40px;
    }
    .toggle input { height: 18px; width: 18px; }
    button, a.button {
      align-items: center;
      background: var(--text);
      border: 1px solid var(--text);
      border-radius: 8px;
      color: white;
      cursor: pointer;
      display: inline-flex;
      font: inherit;
      font-weight: 650;
      gap: 8px;
      justify-content: center;
      min-height: 40px;
      padding: 9px 14px;
      text-decoration: none;
      white-space: nowrap;
    }
    a.button.secondary {
      background: var(--surface);
      border-color: var(--line);
      color: var(--text);
    }
    button:disabled {
      cursor: wait;
      opacity: 0.72;
    }
    .metrics {
      display: grid;
      gap: 12px;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      margin-bottom: 18px;
    }
    .metric {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      padding: 15px;
    }
    .metric span {
      color: var(--muted);
      display: block;
      font-size: 12px;
      margin-bottom: 7px;
    }
    .metric strong {
      font-size: 25px;
      line-height: 1;
    }
    .panel {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }
    .panel-head {
      align-items: center;
      border-bottom: 1px solid var(--line);
      display: flex;
      justify-content: space-between;
      padding: 14px 16px;
    }
    .panel-head h2 {
      font-size: 16px;
      margin: 0;
    }
    .status {
      color: var(--muted);
      font-size: 13px;
    }
    .table-wrap { overflow-x: auto; }
    table {
      border-collapse: collapse;
      min-width: 1180px;
      width: 100%;
    }
    th, td {
      border-bottom: 1px solid var(--line);
      padding: 11px 12px;
      text-align: right;
      vertical-align: middle;
      white-space: nowrap;
    }
    th {
      background: var(--surface-2);
      color: #41514a;
      font-size: 12px;
      letter-spacing: 0;
      position: sticky;
      top: 77px;
      z-index: 5;
    }
    td.company {
      max-width: 250px;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .pill {
      border-radius: 999px;
      display: inline-flex;
      font-size: 12px;
      font-weight: 700;
      padding: 4px 9px;
    }
    .strong { background: var(--green-2); color: var(--green); }
    .medium { background: var(--amber-2); color: var(--amber); }
    .rejected { background: var(--red-2); color: var(--red); }
    .score {
      border-radius: 7px;
      display: inline-block;
      font-weight: 750;
      min-width: 40px;
      padding: 5px 8px;
      text-align: center;
    }
    .empty {
      color: var(--muted);
      padding: 28px 16px;
      text-align: center;
    }
    .note {
      color: var(--muted);
      font-size: 12px;
      margin-top: 14px;
    }
    @media (max-width: 860px) {
      header { padding: 16px; position: static; }
      main { padding: 16px; }
      .topbar { align-items: flex-start; flex-direction: column; }
      .toolbar { grid-template-columns: 1fr; }
      .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      th { top: 0; }
      button, a.button { width: 100%; }
    }
  </style>
</head>
<body>
  <header>
    <div class="topbar">
      <div>
        <h1>ماسح فرص التداول المتأرجح في تاسي</h1>
        <div class="subtitle">أداة تحليلية لسوق الأسهم السعودي الرئيسي فقط. ليست توصية مالية.</div>
      </div>
      <a class="button secondary" href="/intraday">نسخة أثناء السوق</a>
      <a class="button secondary" href="/docs">توثيق API</a>
    </div>
  </header>
  <main>
    <section class="toolbar" aria-label="أدوات الفحص">
      <label>
        عدد الرموز للفحص
        <input id="limit" type="number" min="1" max="500" value="300" />
      </label>
      <label class="toggle">
        <input id="includeRejected" type="checkbox" checked />
        عرض المرفوضة
      </label>
      <div></div>
      <button id="scanBtn" type="button">تشغيل الفحص</button>
      <button id="backtestBtn" type="button">تشغيل الاختبار الخلفي</button>
    </section>

    <section class="metrics" aria-label="ملخص النتائج">
      <div class="metric"><span>عدد النتائج</span><strong id="rowCount">0</strong></div>
      <div class="metric"><span>فرص قوية</span><strong id="strongCount">0</strong></div>
      <div class="metric"><span>فرص متوسطة</span><strong id="mediumCount">0</strong></div>
      <div class="metric"><span>أفضل تقييم</span><strong id="bestScore">-</strong></div>
    </section>

    <section class="metrics" aria-label="ملخص الاختبار الخلفي">
      <div class="metric"><span>عدد الصفقات</span><strong id="btTrades">-</strong></div>
      <div class="metric"><span>نسبة الربح</span><strong id="btWinRate">-</strong></div>
      <div class="metric"><span>إجمالي العائد</span><strong id="btReturn">-</strong></div>
      <div class="metric"><span>أقصى تراجع</span><strong id="btDrawdown">-</strong></div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2>نتائج الفحص</h2>
        <div class="status" id="status">جاهز</div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الرمز</th>
              <th>الشركة</th>
              <th>السعر</th>
              <th>النموذج</th>
              <th>RSI</th>
              <th>الاتجاه</th>
              <th>الحجم</th>
              <th>الدخول</th>
              <th>وقف الخسارة</th>
              <th>الهدف</th>
              <th>العائد/المخاطرة</th>
              <th>حجم الصفقة</th>
              <th>النقاط</th>
              <th>التصنيف</th>
            </tr>
          </thead>
          <tbody id="resultsBody">
            <tr><td class="empty" colspan="14">شغّل الفحص لعرض النتائج.</td></tr>
          </tbody>
        </table>
      </div>
    </section>
    <p class="note">تُحمّل البيانات من Yahoo Finance عبر yfinance. رموز السوق السعودي الرئيسي محفوظة محليًا ويمكن تحديثها عند تغير الإدراجات.</p>
  </main>

  <script>
    const scanBtn = document.getElementById("scanBtn");
    const backtestBtn = document.getElementById("backtestBtn");
    const statusEl = document.getElementById("status");
    const bodyEl = document.getElementById("resultsBody");

    function fmt(value, digits = 2) {
      if (value === null || value === undefined || Number.isNaN(Number(value))) return "-";
      return Number(value).toFixed(digits);
    }

    function ratingClass(row) {
      if (row.score >= 80) return "strong";
      if (row.score >= 65) return "medium";
      return "rejected";
    }

    function translateRating(row) {
      if (row.score >= 80) return "فرصة تحليلية قوية";
      if (row.score >= 65) return "فرصة تحليلية متوسطة";
      return "مرفوضة";
    }

    function translateTrend(value) {
      const map = { Bullish: "صاعد", Improving: "يتحسن", Weak: "ضعيف" };
      return map[value] || value || "-";
    }

    function translatePattern(value) {
      if (!value || value === "None") return "لا يوجد";
      const map = {
        "Bullish Engulfing": "ابتلاع شرائي",
        "Hammer": "مطرقة",
        "Morning Star": "نجمة الصباح",
        "Doji": "دوجي",
        "Piercing Pattern": "اختراق شرائي",
        "Three White Soldiers": "ثلاثة جنود بيض",
        "Bearish Engulfing": "ابتلاع بيعي",
        "Shooting Star": "شهاب"
      };
      return value.split(", ").map(item => map[item] || item).join("، ");
    }

    function updateMetrics(rows) {
      document.getElementById("rowCount").textContent = rows.length;
      document.getElementById("strongCount").textContent = rows.filter(row => row.score >= 80).length;
      document.getElementById("mediumCount").textContent = rows.filter(row => row.score >= 65 && row.score < 80).length;
      document.getElementById("bestScore").textContent = rows.length ? Math.max(...rows.map(row => row.score)) : "-";
    }

    function renderRows(rows) {
      updateMetrics(rows);
      if (!rows.length) {
        bodyEl.innerHTML = '<tr><td class="empty" colspan="14">لا توجد نتائج مطابقة للفلاتر الحالية.</td></tr>';
        return;
      }
      bodyEl.innerHTML = rows.map(row => {
        const cls = ratingClass(row);
        return `
          <tr>
            <td><strong>${row.symbol}</strong></td>
            <td class="company" title="${row.company}">${row.company}</td>
            <td>${fmt(row.current_price)}</td>
            <td>${translatePattern(row.pattern)}</td>
            <td>${fmt(row.rsi)}</td>
            <td>${translateTrend(row.trend)}</td>
            <td>${fmt(row.volume_ratio)}x</td>
            <td>${fmt(row.entry)}</td>
            <td>${fmt(row.stop_loss)}</td>
            <td>${fmt(row.target)}</td>
            <td>${fmt(row.risk_reward)}</td>
            <td>${row.position_size}</td>
            <td><span class="score ${cls}">${row.score}</span></td>
            <td><span class="pill ${cls}">${translateRating(row)}</span></td>
          </tr>
        `;
      }).join("");
    }

    async function runScan() {
      const limit = document.getElementById("limit").value || 20;
      const includeRejected = document.getElementById("includeRejected").checked;
      scanBtn.disabled = true;
      statusEl.textContent = "جاري الفحص...";
      try {
        const response = await fetch(`/scan?limit=${encodeURIComponent(limit)}&include_rejected=${includeRejected}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const payload = await response.json();
        renderRows(payload.results || []);
        statusEl.textContent = `تم تحميل ${payload.count} نتيجة. تم تخطي ${payload.skipped_unavailable || 0} رمز غير متوفر في Yahoo.`;
      } catch (error) {
        statusEl.textContent = `فشل الفحص: ${error.message}`;
      } finally {
        scanBtn.disabled = false;
      }
    }

    async function runBacktest() {
      const limit = document.getElementById("limit").value || 20;
      backtestBtn.disabled = true;
      statusEl.textContent = "جاري تشغيل الاختبار الخلفي...";
      try {
        const response = await fetch(`/backtest?limit=${encodeURIComponent(limit)}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const summary = await response.json();
        document.getElementById("btTrades").textContent = summary.trades;
        document.getElementById("btWinRate").textContent = `${summary.win_rate_pct}%`;
        document.getElementById("btReturn").textContent = `${summary.total_return_pct}%`;
        document.getElementById("btDrawdown").textContent = `${summary.max_drawdown_pct}%`;
        statusEl.textContent = "اكتمل الاختبار الخلفي";
      } catch (error) {
        statusEl.textContent = `فشل الاختبار الخلفي: ${error.message}`;
      } finally {
        backtestBtn.disabled = false;
      }
    }

    scanBtn.addEventListener("click", runScan);
    backtestBtn.addEventListener("click", runBacktest);
    runScan();
  </script>
</body>
</html>
"""


INTRADAY_DASHBOARD_HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ماسح تاسي اللحظي</title>
  <style>
    :root {
      --bg: #f5f7f8;
      --surface: #ffffff;
      --surface-2: #eef4f5;
      --text: #18211f;
      --muted: #62706d;
      --line: #d7e0df;
      --green: #13725d;
      --green-2: #dff3ec;
      --amber: #946400;
      --amber-2: #fff1cf;
      --red: #ad3838;
      --red-2: #ffe3e3;
      --blue: #245c9f;
      --blue-2: #e1edfb;
      --shadow: 0 14px 34px rgba(24, 35, 31, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: "Segoe UI", Tahoma, Arial, sans-serif;
      font-size: 15px;
    }
    header {
      background: var(--surface);
      border-bottom: 1px solid var(--line);
      padding: 18px 24px;
      position: sticky;
      top: 0;
      z-index: 10;
    }
    .topbar {
      align-items: center;
      display: flex;
      gap: 14px;
      justify-content: space-between;
      margin: 0 auto;
      max-width: 1380px;
    }
    .actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    h1 {
      font-size: 22px;
      line-height: 1.2;
      margin: 0;
    }
    .subtitle {
      color: var(--muted);
      margin-top: 4px;
      font-size: 13px;
    }
    main {
      margin: 0 auto;
      max-width: 1380px;
      padding: 22px 24px 42px;
    }
    .toolbar {
      align-items: end;
      display: grid;
      gap: 14px;
      grid-template-columns: 150px 150px 170px 170px 1fr auto auto;
      margin-bottom: 18px;
    }
    label {
      color: var(--muted);
      display: grid;
      font-size: 12px;
      gap: 7px;
    }
    input, select {
      border: 1px solid var(--line);
      border-radius: 8px;
      color: var(--text);
      font: inherit;
      min-height: 40px;
      padding: 8px 10px;
      width: 100%;
    }
    .toggle {
      align-items: center;
      display: flex;
      gap: 9px;
      min-height: 40px;
    }
    .toggle input { height: 18px; width: 18px; }
    button, a.button {
      align-items: center;
      background: var(--text);
      border: 1px solid var(--text);
      border-radius: 8px;
      color: white;
      cursor: pointer;
      display: inline-flex;
      font: inherit;
      font-weight: 650;
      justify-content: center;
      min-height: 40px;
      padding: 9px 14px;
      text-decoration: none;
      white-space: nowrap;
    }
    a.button.secondary, button.secondary {
      background: var(--surface);
      border-color: var(--line);
      color: var(--text);
    }
    button:disabled { cursor: wait; opacity: 0.72; }
    .metrics {
      display: grid;
      gap: 12px;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      margin-bottom: 18px;
    }
    .metric {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      padding: 15px;
    }
    .metric span {
      color: var(--muted);
      display: block;
      font-size: 12px;
      margin-bottom: 7px;
    }
    .metric strong {
      font-size: 24px;
      line-height: 1;
    }
    .panel {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }
    .panel-head {
      align-items: center;
      border-bottom: 1px solid var(--line);
      display: flex;
      justify-content: space-between;
      padding: 14px 16px;
    }
    .panel-head h2 {
      font-size: 16px;
      margin: 0;
    }
    .status {
      color: var(--muted);
      font-size: 13px;
    }
    .table-wrap { overflow-x: auto; }
    table {
      border-collapse: collapse;
      min-width: 1320px;
      width: 100%;
    }
    th, td {
      border-bottom: 1px solid var(--line);
      padding: 11px 12px;
      text-align: right;
      vertical-align: middle;
      white-space: nowrap;
    }
    th {
      background: var(--surface-2);
      color: #41514a;
      font-size: 12px;
      position: sticky;
      top: 77px;
      z-index: 5;
    }
    td.company {
      max-width: 230px;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .pill {
      border-radius: 999px;
      display: inline-flex;
      font-size: 12px;
      font-weight: 700;
      padding: 4px 9px;
    }
    .strong { background: var(--green-2); color: var(--green); }
    .medium { background: var(--amber-2); color: var(--amber); }
    .watch { background: var(--blue-2); color: var(--blue); }
    .rejected { background: var(--red-2); color: var(--red); }
    .score {
      border-radius: 7px;
      display: inline-block;
      font-weight: 750;
      min-width: 40px;
      padding: 5px 8px;
      text-align: center;
    }
    .empty {
      color: var(--muted);
      padding: 28px 16px;
      text-align: center;
    }
    .note {
      color: var(--muted);
      font-size: 12px;
      margin-top: 14px;
    }
    @media (max-width: 960px) {
      header { padding: 16px; position: static; }
      main { padding: 16px; }
      .topbar { align-items: flex-start; flex-direction: column; }
      .toolbar { grid-template-columns: 1fr; }
      .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      th { top: 0; }
      button, a.button { width: 100%; }
    }
  </style>
</head>
<body>
  <header>
    <div class="topbar">
      <div>
        <h1>ماسح تاسي أثناء السوق</h1>
        <div class="subtitle">مراقبة لحظية بفواصل 15/30/60 دقيقة. ليست توصية شراء أو بيع.</div>
      </div>
      <div class="actions">
        <a class="button secondary" href="/">نسخة بعد الإغلاق</a>
        <a class="button secondary" href="/docs">توثيق API</a>
      </div>
    </div>
  </header>
  <main>
    <section class="toolbar" aria-label="أدوات الفحص اللحظي">
      <label>
        الفاصل الزمني
        <select id="interval">
          <option value="15m" selected>15 دقيقة</option>
          <option value="30m">30 دقيقة</option>
          <option value="60m">60 دقيقة</option>
        </select>
      </label>
      <label>
        عدد الرموز
        <input id="limit" type="number" min="1" max="500" value="80" />
      </label>
      <label>
        التحديث التلقائي
        <select id="refresh">
          <option value="0">إيقاف</option>
          <option value="60">كل 60 ثانية</option>
          <option value="120" selected>كل 120 ثانية</option>
          <option value="300">كل 5 دقائق</option>
        </select>
      </label>
      <label class="toggle">
        <input id="includeRejected" type="checkbox" />
        عرض المرفوضة
      </label>
      <div></div>
      <button id="scanBtn" type="button">تشغيل الفحص</button>
      <button id="autoBtn" class="secondary" type="button">تشغيل التحديث</button>
    </section>

    <section class="metrics" aria-label="ملخص الفحص اللحظي">
      <div class="metric"><span>عدد النتائج</span><strong id="rowCount">0</strong></div>
      <div class="metric"><span>فرص قوية</span><strong id="strongCount">0</strong></div>
      <div class="metric"><span>فرص متوسطة</span><strong id="mediumCount">0</strong></div>
      <div class="metric"><span>قائمة مراقبة</span><strong id="watchCount">0</strong></div>
      <div class="metric"><span>آخر تحديث</span><strong id="lastRun">-</strong></div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2>نتائج المراقبة اللحظية</h2>
        <div class="status" id="status">جاهز</div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>الرمز</th>
              <th>الشركة</th>
              <th>الفاصل</th>
              <th>آخر شمعة</th>
              <th>السعر</th>
              <th>النموذج</th>
              <th>RSI</th>
              <th>الاتجاه</th>
              <th>الحجم</th>
              <th>اختراق</th>
              <th>الدخول</th>
              <th>وقف الخسارة</th>
              <th>الهدف</th>
              <th>العائد/المخاطرة</th>
              <th>النقاط</th>
              <th>الحالة</th>
            </tr>
          </thead>
          <tbody id="resultsBody">
            <tr><td class="empty" colspan="16">شغّل الفحص اللحظي لعرض النتائج.</td></tr>
          </tbody>
        </table>
      </div>
    </section>
    <p class="note">هذه الصفحة مخصصة للمراقبة أثناء الجلسة. بيانات Yahoo Finance قد تكون متأخرة أو غير مكتملة، لذلك استخدم النتائج كتنبيه تحليلي فقط.</p>
  </main>

  <script>
    const scanBtn = document.getElementById("scanBtn");
    const autoBtn = document.getElementById("autoBtn");
    const statusEl = document.getElementById("status");
    const bodyEl = document.getElementById("resultsBody");
    let timer = null;

    function fmt(value, digits = 2) {
      if (value === null || value === undefined || Number.isNaN(Number(value))) return "-";
      return Number(value).toFixed(digits);
    }

    function shortTime(value) {
      if (!value) return "-";
      return String(value).replace("+03:00", "").replace("00:00", "").trim();
    }

    function rowClass(row) {
      if (row.status === "Rejected") return "rejected";
      if (row.status === "Watchlist") return "watch";
      if (row.score >= 80) return "strong";
      if (row.score >= 65) return "medium";
      if (row.score >= 50) return "watch";
      return "rejected";
    }

    function translateRating(row) {
      if (row.status === "Rejected") return "مرفوضة";
      if (row.status === "Watchlist") return "مراقبة";
      if (row.score >= 80) return "فرصة لحظية قوية";
      if (row.score >= 65) return "فرصة لحظية متوسطة";
      if (row.score >= 50) return "مراقبة";
      return "مرفوضة";
    }

    function translateTrend(value) {
      const map = {
        "Bullish intraday": "صاعد لحظيًا",
        "Improving intraday": "يتحسن لحظيًا",
        "Weak intraday": "ضعيف لحظيًا"
      };
      return map[value] || value || "-";
    }

    function translatePattern(value) {
      if (!value || value === "None") return "لا يوجد";
      const map = {
        "Bullish Engulfing": "ابتلاع شرائي",
        "Hammer": "مطرقة",
        "Morning Star": "نجمة الصباح",
        "Doji": "دوجي",
        "Piercing Pattern": "اختراق شرائي",
        "Three White Soldiers": "ثلاثة جنود بيض",
        "Bearish Engulfing": "ابتلاع بيعي",
        "Shooting Star": "شهاب"
      };
      return value.split(", ").map(item => map[item] || item).join("، ");
    }

    function updateMetrics(rows) {
      document.getElementById("rowCount").textContent = rows.length;
      document.getElementById("strongCount").textContent = rows.filter(row => row.status === "Accepted" && row.score >= 80).length;
      document.getElementById("mediumCount").textContent = rows.filter(row => row.status === "Accepted" && row.score >= 65 && row.score < 80).length;
      document.getElementById("watchCount").textContent = rows.filter(row => row.status === "Watchlist").length;
      document.getElementById("lastRun").textContent = new Date().toLocaleTimeString("ar-SA", { hour: "2-digit", minute: "2-digit" });
    }

    function renderRows(rows) {
      updateMetrics(rows);
      if (!rows.length) {
        bodyEl.innerHTML = '<tr><td class="empty" colspan="16">لا توجد إشارات لحظية مطابقة للفلاتر الحالية.</td></tr>';
        return;
      }
      bodyEl.innerHTML = rows.map(row => {
        const cls = rowClass(row);
        return `
          <tr>
            <td><strong>${row.symbol}</strong></td>
            <td class="company" title="${row.company}">${row.company}</td>
            <td>${row.interval}</td>
            <td>${shortTime(row.last_update)}</td>
            <td>${fmt(row.current_price)}</td>
            <td>${translatePattern(row.pattern)}</td>
            <td>${fmt(row.rsi)}</td>
            <td>${translateTrend(row.intraday_trend)}</td>
            <td>${fmt(row.volume_ratio)}x</td>
            <td>${row.breakout ? "نعم" : "لا"}</td>
            <td>${fmt(row.entry)}</td>
            <td>${fmt(row.stop_loss)}</td>
            <td>${fmt(row.target)}</td>
            <td>${fmt(row.risk_reward)}</td>
            <td><span class="score ${cls}">${row.score}</span></td>
            <td><span class="pill ${cls}">${translateRating(row)}</span></td>
          </tr>
        `;
      }).join("");
    }

    async function runScan() {
      const interval = document.getElementById("interval").value;
      const limit = document.getElementById("limit").value || 80;
      const includeRejected = document.getElementById("includeRejected").checked;
      scanBtn.disabled = true;
      statusEl.textContent = "جاري الفحص اللحظي...";
      try {
        const response = await fetch(`/intraday-data?interval=${encodeURIComponent(interval)}&limit=${encodeURIComponent(limit)}&include_rejected=${includeRejected}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const payload = await response.json();
        renderRows(payload.results || []);
        statusEl.textContent = `تم تحميل ${payload.count} نتيجة على فاصل ${payload.interval}. تم تخطي ${payload.skipped_unavailable || 0} رمز غير متوفر في Yahoo.`;
      } catch (error) {
        statusEl.textContent = `فشل الفحص اللحظي: ${error.message}`;
      } finally {
        scanBtn.disabled = false;
      }
    }

    function stopAutoRefresh() {
      if (timer) clearInterval(timer);
      timer = null;
      autoBtn.textContent = "تشغيل التحديث";
    }

    function startAutoRefresh() {
      const seconds = Number(document.getElementById("refresh").value || 0);
      stopAutoRefresh();
      if (!seconds) {
        statusEl.textContent = "التحديث التلقائي متوقف";
        return;
      }
      timer = setInterval(runScan, seconds * 1000);
      autoBtn.textContent = "إيقاف التحديث";
      statusEl.textContent = `التحديث التلقائي يعمل كل ${seconds} ثانية`;
    }

    scanBtn.addEventListener("click", runScan);
    autoBtn.addEventListener("click", () => timer ? stopAutoRefresh() : startAutoRefresh());
    document.getElementById("refresh").addEventListener("change", () => {
      if (timer) startAutoRefresh();
    });
    runScan();
    startAutoRefresh();
  </script>
</body>
</html>
"""
