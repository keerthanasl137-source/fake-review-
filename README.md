# ReviewLens

## Run locally
    pip install -r requirements.txt
    python train.py        # needs internet, downloads the dataset
    python test_app.py
    python app.py          # open http://127.0.0.1:5000

## Put on GitHub
Create an empty repository named reviewlens, unzip the project, then in that folder:

    git init && git add . && git commit -m "ReviewLens"
    git branch -M main
    git remote add origin https://github.com/Klisa2005/reviewlens.git
    git push -u origin main

## Deploy on Render
Sign in to render.com with GitHub > New > Blueprint > choose reviewlens > Apply.
Open the URL Render shows, from your phone, and check every page and /health.

## Notes
- Free Render services sleep when idle: open the site a few minutes before the demo.
- SQLite data on the free plan resets on restart or redeploy. Keep a demo CSV ready.
- All visitors share one review list and there is no login.
- Dataset: Women's Clothing E-Commerce Reviews.
