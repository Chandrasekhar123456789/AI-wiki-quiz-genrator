import json
from backend import database, models, scraper, llm_quiz_generator
from backend import schemas
DB = database.init_db()

def process_url(url: str) -> schemas.QuizRecordOut:
    existing = DB.query(models.QuizRecord).filter(models.QuizRecord.url == url).first()
    if existing:
        data = json.loads(existing.full_quiz_data) if existing.full_quiz_data else {}
        return schemas.QuizRecordOut(id=existing.id, url=existing.url, title=existing.title, date_generated=existing.date_generated, scraped_content=existing.scraped_content, full_quiz_data=data)
    art = scraper.scrape_wikipedia(url)
    title = art.get('title','')
    clean_text = art.get('clean_text','')
    sections = art.get('sections',[])
    quiz, related = llm_quiz_generator.generate_with_llm(title, clean_text)
    out = {
        "id": None,
        "url": url,
        "title": title,
        "summary": clean_text[:800],
        "key_entities": {},
        "sections": sections,
        "quiz": quiz,
        "related_topics": related
    }
    rec = models.QuizRecord(url=url, title=title, scraped_content=clean_text, full_quiz_data=json.dumps(out, ensure_ascii=False), raw_html=art.get('html',''))
    DB.add(rec); DB.commit(); DB.refresh(rec)
    out['id'] = rec.id
    return schemas.QuizRecordOut(id=rec.id, url=rec.url, title=rec.title, date_generated=rec.date_generated, scraped_content=rec.scraped_content, full_quiz_data=out)

def list_history():
    rows = DB.query(models.QuizRecord).order_by(models.QuizRecord.date_generated.desc()).all()
    res = []
    for r in rows:
        res.append(schemas.QuizRecordList(id=r.id, url=r.url, title=r.title, date_generated=r.date_generated))
    return res

def get_record(rid:int):
    r = DB.query(models.QuizRecord).filter(models.QuizRecord.id==rid).first()
    if not r:
        return None
    data = json.loads(r.full_quiz_data) if r.full_quiz_data else {}
    return schemas.QuizRecordOut(id=r.id, url=r.url, title=r.title, date_generated=r.date_generated, scraped_content=r.scraped_content, full_quiz_data=data)
