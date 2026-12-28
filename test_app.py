import io, os
os.environ["DB_PATH"]="test.db"
from app import app
c=app.test_client()
for u in ["/","/health","/static/app.js","/static/style.css","/api/reviews","/api/report.csv"]: assert c.get(u).status_code==200,u
r=c.post("/api/analyse",json={"product":"Dress","reviews":"I love it, fits perfectly and looks great\nTerrible quality, very disappointed, returned it\nIt is okay, nothing special"})
assert r.status_code==200; print([(x["sentiment"],x["confidence"]) for x in r.json["results"]])
assert c.post("/api/analyse",json={}).status_code==400
f=lambda b,n:c.post("/api/csv",data={"file":(io.BytesIO(b),n)})
assert f(b"product,review\nTop,Beautiful and soft\n","a.csv").status_code==200
assert f(b"x\n1\n","a.csv").status_code==400 and f(b"x","a.txt").status_code==400
i=c.get("/api/reviews").json["reviews"][0]["id"]
assert c.delete(f"/api/reviews/{i}").status_code==200
os.remove("test.db"); print("ALL TESTS PASSED")
