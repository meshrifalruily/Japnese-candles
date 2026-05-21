# Saudi TASI Swing Scanner

MVP تعليمي لتحليل فرص التداول المتأرجح في السوق السعودي الرئيسي TASI فقط. لا يمثل توصية شراء أو بيع ولا يغني عن استشارة مالية متخصصة.

## التثبيت

من جذر المشروع:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r saudi_stock_trader/requirements.txt
```

## تشغيل الفاحص من سطر الأوامر

فحص كل الرموز المتاحة في القائمة:

```bash
python3 -m saudi_stock_trader.main
```

تجربة سريعة على أول 10 رموز:

```bash
python3 -m saudi_stock_trader.main --limit 10
```

إظهار المقبول والمرفوض:

```bash
python3 -m saudi_stock_trader.main --limit 10 --include-rejected
```

تُحفظ النتائج في:

```text
saudi_stock_trader/reports/results.csv
```

## تشغيل FastAPI

```bash
uvicorn saudi_stock_trader.api:app --host 127.0.0.1 --port 8000
```

الروابط:

- Health: `http://127.0.0.1:8000/health`
- Scan: `http://127.0.0.1:8000/scan?limit=10`
- Backtest: `http://127.0.0.1:8000/backtest?limit=20`
- Swagger UI: `http://127.0.0.1:8000/docs`

## الاختبار الخلفي

```bash
python3 -m saudi_stock_trader.main --backtest --backtest-limit 40
```

الإعدادات الأساسية مثل رأس المال، المخاطرة، العمولة، الانزلاق السعري، وحدود الفلترة موجودة في `saudi_stock_trader/config.py`.
