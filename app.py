from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd, numpy as np
from pathlib import Path
from io import BytesIO
app=Flask(__name__)
ROOT=Path(__file__).resolve().parent
DEFAULT=ROOT/'data'/'order_dataset.csv'
REQUIRED=['Item Name','Category','Version','Item Code','Item ID','Buyer ID','Transaction ID','Date','Final Quantity','Total Revenue','Price Reductions','Refunds','Final Revenue','Sales Tax','Overall Revenue','Refunded Item Count','Purchased Item Count']
data=pd.read_csv(DEFAULT)
def prep(frame):
    missing=[c for c in REQUIRED if c not in frame.columns]
    if missing: raise ValueError('Missing required columns: '+', '.join(missing))
    d=frame.copy()
    for c in ['Final Quantity','Total Revenue','Price Reductions','Refunds','Final Revenue','Sales Tax','Overall Revenue','Refunded Item Count','Purchased Item Count']:
        d[c]=pd.to_numeric(d[c],errors='coerce').fillna(0)
    d['Date Parsed']=pd.to_datetime(d['Date'],dayfirst=True,errors='coerce')
    d['Bought']=d['Final Quantity'].clip(lower=0); d['Returned']=d['Final Quantity'].clip(upper=0).abs()
    return d
def chosen():
    d=prep(data); c=request.args.get('category','All'); p=request.args.get('product','All')
    if c!='All': d=d[d.Category.astype(str)==c]
    if p!='All': d=d[d['Item Name'].astype(str)==p]
    if request.args.get('start'): d=d[d['Date Parsed']>=pd.to_datetime(request.args['start'])]
    if request.args.get('end'): d=d[d['Date Parsed']<pd.to_datetime(request.args['end'])+pd.Timedelta(days=1)]
    return d
def n(x): return round(float(x),2) if pd.notna(x) and np.isfinite(x) else 0
@app.route('/')
def home(): return render_template('index.html')
@app.route('/api/options')
def options():
    d=prep(data); dates=d['Date Parsed'].dropna()
    return jsonify(categories=sorted(d.Category.astype(str).unique()),products=sorted(d['Item Name'].astype(str).unique()),min_date=dates.min().strftime('%Y-%m-%d') if len(dates) else '',max_date=dates.max().strftime('%Y-%m-%d') if len(dates) else '',rows=len(d))
@app.route('/api/analysis')
def analysis():
    d=chosen(); bought=d.Bought.sum(); returned=d.Returned.sum(); kept=max(bought-returned,0)
    cat=d.groupby('Category').agg(bought=('Bought','sum'),returned=('Returned','sum')).reset_index().sort_values('returned',ascending=False)
    prod=d.groupby('Item Name').Returned.sum().sort_values(ascending=False).head(8)
    t=d.dropna(subset=['Date Parsed']).copy(); t['Month']=t['Date Parsed'].dt.to_period('M').dt.to_timestamp(); t=t.groupby('Month').agg(bought=('Bought','sum'),returned=('Returned','sum')).reset_index()
    positive=d[d['Final Quantity']>0]; stats=d[['Final Quantity','Total Revenue','Price Reductions','Refunds','Final Revenue','Sales Tax','Overall Revenue']].describe().round(2).replace({np.nan:None}).to_dict()
    return jsonify(kpis=dict(orders=int(positive['Transaction ID'].nunique()),bought=n(bought),returned=n(returned),kept=n(kept),rate=n(returned/bought*100 if bought else 0),refunds=n(abs(d.Refunds.sum())),revenue=n(d['Final Revenue'].sum()),gross=n(positive['Overall Revenue'].sum()),buyers=int(d['Buyer ID'].nunique()),return_records=int((d['Final Quantity']<0).sum())),status=dict(labels=['Returned','Not returned'],values=[n(returned),n(kept)]),categories=dict(labels=cat.Category.astype(str).tolist(),values=cat.returned.round(2).tolist()),products=dict(labels=prod.index.astype(str).tolist(),values=prod.round(2).tolist()),monthly=dict(labels=t.Month.dt.strftime('%b %Y').tolist(),bought=t.bought.round(2).tolist(),returned=t.returned.round(2).tolist()),eda=dict(rows=len(d),columns=len(REQUIRED),missing=int(d[REQUIRED].isna().sum().sum()),duplicates=int(d.duplicated(subset=REQUIRED).sum()),categories=int(d.Category.nunique()),products=int(d['Item Name'].nunique()),top_category=str(cat.iloc[0].Category) if len(cat) else '—',top_product=str(prod.index[0]) if len(prod) else '—',stats=stats))
@app.route('/api/upload',methods=['POST'])
def upload():
    global data
    f=request.files.get('dataset')
    if not f or not f.filename.lower().endswith('.csv'): return jsonify(error='Choose a CSV file.'),400
    try:
        candidate=pd.read_csv(f); prep(candidate); data=candidate
        return jsonify(message='Dataset uploaded successfully',rows=len(data))
    except Exception as e: return jsonify(error=str(e)),400
@app.route('/api/download')
def download():
    out=BytesIO(); chosen().drop(columns=['Date Parsed','Bought','Returned'],errors='ignore').to_csv(out,index=False); out.seek(0)
    return send_file(out,mimetype='text/csv',as_attachment=True,download_name='return_trap_analysis.csv')
@app.route('/api/reset',methods=['POST'])
def reset():
    global data; data=pd.read_csv(DEFAULT); return jsonify(message='Original dataset restored')
if __name__=='__main__': app.run(debug=True)
