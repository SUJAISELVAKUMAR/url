from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, URL
from schemas import URLCreate, URLResponse, URLInfo
from utils import generate_code

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE SHORT URL
@app.post("/shorten", response_model=URLResponse)
def shorten_url(data: URLCreate, db: Session = Depends(get_db)):
    code = generate_code()

    while db.query(URL).filter(URL.short_code == code).first():
        code = generate_code()

    url_obj = URL(original_url=data.original_url, short_code=code)
    db.add(url_obj)
    db.commit()
    db.refresh(url_obj)

    return {"short_url": f"http://localhost:8000/{code}"}


# 🧭 REDIRECT
@app.get("/{code}")
def redirect(code: str, db: Session = Depends(get_db)):
    url_item = db.query(URL).filter(URL.short_code == code).first()

    if not url_item:
        raise HTTPException(status_code=404, detail="URL not found")

    url_item.visit_count += 1
    db.commit()
    return RedirectResponse(url_item.original_url)


# 📌 GET ALL URLS
@app.get("/urls/all")
def get_all_urls(db: Session = Depends(get_db)):
    items = db.query(URL).all()
    return items


# 📌 GET DETAILS of ONE URL
@app.get("/urls/{code}", response_model=URLInfo)
def get_url_details(code: str, db: Session = Depends(get_db)):
    url_item = db.query(URL).filter(URL.short_code == code).first()

    if not url_item:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "original_url": url_item.original_url,
        "short_code": url_item.short_code,
        "visit_count": url_item.visit_count,
        "created_at": url_item.created_at
    }


# 📊 GET ANALYTICS
@app.get("/analytics/{code}")
def analytics(code: str, db: Session = Depends(get_db)):
    url_item = db.query(URL).filter(URL.short_code == code).first()

    if not url_item:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "short_code": code,
        "visits": url_item.visit_count
    }
