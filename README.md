# The Return Trap — Retail Intelligence Dashboard

A responsive Flask analytics dashboard for product returns, revenue, and order trends.

## Features
- Modern dark navy / violet analytics interface
- CSV upload with required-column validation
- KPI cards, return breakdown, category/product analysis, monthly trends
- Category, product and date filters
- EDA data-quality metrics and descriptive statistics
- Download filtered CSV and restore the original dataset

## Dataset note
The supplied CSV contains 70,052 rows and 17 columns. It has no Payment Mode column, so payment-mode analysis is not included.

## Run in VS Code
```bash
python -m venv venv
```
Windows: `venv\\Scripts\\activate`  
macOS/Linux: `source venv/bin/activate`

```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Chart.js and Google Fonts load from CDNs, so internet is needed for chart visuals and custom fonts.

## GitHub
```bash
git init
git add .
git commit -m "Build The Return Trap dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

## Metric definitions
- Purchase units: positive `Final Quantity` values.
- Returned units: absolute values of negative `Final Quantity` values.
- Retained units: purchased units minus returned units (floored at zero).
- Return rate: returned units / purchased units × 100.
- Orders: unique `Transaction ID` among positive-quantity rows.
- Refund value: absolute sum of `Refunds`.
