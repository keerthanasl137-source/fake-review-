import json, os, sqlite3, io, collections
import joblib, numpy as np, pandas as pd
from flask import Flask, request, jsonify, render_template, Response
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from preprocess import clean

app=Flask(__name__); app.config["MAX_CONTENT_LENGTH"]=2*1024*1024
model=joblib.load("model.joblib"); METRICS=json.load(open("metrics.json"))
DB=os.environ.get("DB_PATH","reviews.db")
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS r(id INTEGER PRIMARY KEY,product TEXT,review TEXT,sentiment TEXT,confidence REAL,created TEXT DEFAULT CURRENT_TIMESTAMP)")
    return c
def bad(m,code=400): return jsonify(error=m),code

def analyse(product,texts):
    texts=[t.strip()[:3000] for t in texts if clean(t)]
    if not texts: return []
    probs=model.predict_proba(texts)
    out=[{"product":product[i] if isinstance(product,list) else product,"review":t,
          "sentiment":str(model.classes_[np.argmax(p)]),"confidence":round(float(p.max())*100,1)} for i,(t,p) in enumerate(zip(texts,probs))]
    c=db()
    with c: c.executemany("INSERT INTO r(product,review,sentiment,confidence) VALUES(:product,:review,:sentiment,:confidence)",out)
    c.close(); return out

def summary(rows):
    n=len(rows); cnt={k:sum(r["sentiment"]==k for r in rows) for k in ("positive","neutral","negative")}
    pct={k:round(v*100/n,1) if n else 0 for k,v in cnt.items()}
    def words(s):
        w=collections.Counter(x for r in rows if r["sentiment"]==s for x in set(clean(r["review"]).split()) if len(x)>2 and x not in ENGLISH_STOP_WORDS and x!="not")
        return [k for k,_ in w.most_common(6)]
    text="No reviews yet." if not n else f"{n} review(s): {pct['positive']}% positive, {pct['neutral']}% neutral, {pct['negative']}% negative."
    return dict(total=n,counts=cnt,percent=pct,text=text,praise=words("positive"),complaints=words("negative"))

@app.get("/")
def home(): return render_template("index.html",m=METRICS)
@app.get("/health")
def health(): return jsonify(status="ok")

@app.post("/api/analyse")
def api_analyse():
    d=request.get_json(silent=True) or {}
    name=str(d.get("product","")).strip(); text=str(d.get("reviews",""))
    if not name: return bad("Enter a product name.")
    lines=[x for x in text.splitlines() if x.strip()][:200]
    res=analyse(name,lines)
    if not res: return bad("Enter at least one review with words in English.")
    return jsonify(results=res,summary=summary(res))

@app.post("/api/csv")
def api_csv():
    f=request.files.get("file")
    if not f or not f.filename.lower().endswith(".csv"): return bad("Choose a .csv file.")
    try: df=pd.read_csv(f)
    except Exception: return bad("Could not read this CSV. Save it as UTF-8 and retry.")
    df.columns=df.columns.str.strip().str.lower()
    if "review" not in df: return bad("The CSV needs a column named 'review'.")
    df=df.dropna(subset=["review"]).head(2000)
    df=df[df.review.map(lambda t:bool(clean(t)))]
    names=df["product"].fillna("Unknown").astype(str).tolist() if "product" in df else ["CSV upload"]*len(df)
    res=analyse(names,df.review.astype(str).tolist())
    if not res: return bad("No usable reviews found.")
    return jsonify(results=res,summary=summary(res))

def rows():
    p=request.args.get("product",""); c=db()
    out=[dict(x) for x in c.execute("SELECT * FROM r WHERE (?='' OR product=?) ORDER BY id DESC",(p,p))]; c.close(); return out
@app.get("/api/reviews")
def reviews():
    r=rows(); c=db()
    names=[x[0] for x in c.execute("SELECT DISTINCT product FROM r ORDER BY 1")]; c.close()
    by={n:{"positive":0,"neutral":0,"negative":0} for n in names}
    for x in r: by[x["product"]][x["sentiment"]]+=1
    return jsonify(reviews=r,summary=summary(r),products=names,by_product=by)
@app.delete("/api/reviews/<int:i>")
def delete(i):
    c=db()
    with c: n=c.execute("DELETE FROM r WHERE id=?",(i,)).rowcount
    c.close(); return jsonify(ok=True) if n else bad("Review not found.",404)
@app.get("/api/report.csv")
def report():
    df=pd.DataFrame(rows(),columns=["id","product","review","sentiment","confidence","created"])
    for col in ("product","review"): df[col]=df[col].astype(str).str.replace(r"^([=+\-@])",r"'\1",regex=True)
    return Response(df.to_csv(index=False),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=reviewlens_report.csv"})
@app.errorhandler(413)
def big(e): return bad("File is larger than 2 MB.",413)
if __name__=="__main__": app.run(port=int(os.environ.get("PORT",5000)))
