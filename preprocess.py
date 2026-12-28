import re
def clean(t):
    t=re.sub(r"<[^>]+>|https?://\S+"," ",str(t).lower()).replace("n't"," not")
    return " ".join(re.sub(r"[^a-z\s]"," ",t).split())
