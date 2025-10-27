import requests
from bs4 import BeautifulSoup

def scrape_wikipedia(url: str) -> dict:
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    html = resp.text
    soup = BeautifulSoup(html, 'html.parser')
    title_tag = soup.find('h1', id='firstHeading')
    title = title_tag.get_text(strip=True) if title_tag else url
    content_div = soup.find(id='mw-content-text')
    if not content_div:
        return {'title': title, 'clean_text': '', 'sections': [], 'html': html}
    for tag in content_div.select('.infobox, .navbox, table, sup, .reference'):
        tag.decompose()
    paragraphs = []
    for p in content_div.find_all('p'):
        text = p.get_text(strip=True)
        if text:
            paragraphs.append(text)
    clean_text = '\n\n'.join(paragraphs)
    sections = [h.get_text(strip=True) for h in content_div.select('h2 .mw-headline')]
    return {'title': title, 'clean_text': clean_text, 'sections': sections, 'html': html}
