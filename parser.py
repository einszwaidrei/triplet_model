"""Collects texts of information security regulations listed in a Habr article
from consultant.ru and saves them to an Excel file (used to build the thesis corpus)."""
import re

import html2text
import pandas as pd
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

SOURCE_URL = 'https://habr.com/ru/articles/432466/'
OUTPUT_FILE = 'consultant_zakon2.xlsx'

ua = UserAgent()


def get_headers():
    return {'User-Agent': ua.random}


def parse_documents(source_url=SOURCE_URL):
    page = requests.get(source_url, headers=get_headers())
    soup = BeautifulSoup(page.text, 'lxml')

    docs = []
    for item in soup.find_all('li'):
        if re.search(r'consultant', str(item)) is None:
            continue
        link = re.search(r'href=\S*', str(item))
        number_doc = re.search(r'\d{4,7}', link[0]) if link else None
        name = re.search(r'noreferrer">.*\s*(?:<\/a|<\/a>\s)', str(item))
        if not (link and number_doc and name):
            continue

        link = re.sub(r'href=', '', link[0])
        name = re.sub(r'(?:noreferrer">|<\/a|<\/a>\s|\[.*\s*|>)', '', name[0])
        url = ('https://www.consultant.ru/cons/cgi/online.cgi'
               f'?req=doc&base=LAW&n={number_doc[0]}&dst=100001&docaccess=ALWAYS&current=0&content=text'
               '&rnd=LFOSRgUmOqJArPeZ2&_=1742797600120&rnd=LFOSRgUmOqJArPeZ2')

        response = requests.get(url, headers=get_headers())
        text_maker = html2text.HTML2Text()
        text_maker.ignore_links = True
        raw = text_maker.handle(str(BeautifulSoup(response.text, 'html.parser')))
        text = re.sub(r'(?:{"sett.*content":"|{"from.*content":"|\/|\\|}|{|\n|[a-z])', '', raw)

        docs.append({'link': link, 'name': name, 'text': text})

    return pd.DataFrame(docs, columns=['link', 'name', 'text'])


if __name__ == '__main__':
    df = parse_documents()
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"Сохранено документов: {len(df)} -> {OUTPUT_FILE}")
