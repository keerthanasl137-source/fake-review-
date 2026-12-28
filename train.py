"""Train a 3-class neural network (MLP) on real star-rated reviews."""
import re, json, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from preprocess import clean
URL="https://raw.githubusercontent.com/AFAgarap/ecommerce-reviews-analysis/master/Womens%20Clothing%20E-Commerce%20Reviews.csv"
df=pd.read_csv(URL).dropna(subset=["Review Text","Rating"]).drop_duplicates("Review Text")
df["y"]=df.Rating.map({1:"negative",2:"negative",3:"neutral",4:"positive",5:"positive"})
n=df.y.value_counts().min()
df=pd.concat(g.sample(n,random_state=42) for _,g in df.groupby("y"))
a,b,c,d=train_test_split(df["Review Text"],df.y,test_size=.2,stratify=df.y,random_state=42)
model=make_pipeline(TfidfVectorizer(preprocessor=clean,ngram_range=(1,2),min_df=2,max_features=12000,sublinear_tf=True),
    MLPClassifier((64,32),alpha=0.01,batch_size=64,max_iter=8,random_state=42))
model.fit(a,c); p=model.predict(b)
m=classification_report(d,p,output_dict=True)
info={"accuracy":round(m["accuracy"],3),"macro_f1":round(m["macro avg"]["f1-score"],3),"train_size":len(a),"test_size":len(b),
      "labels":list(model.classes_),"confusion_matrix":confusion_matrix(d,p).tolist()}
joblib.dump(model,"model.joblib"); json.dump(info,open("metrics.json","w")); print(info)
