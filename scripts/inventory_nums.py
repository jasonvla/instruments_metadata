import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import csv
import re
import pandas as pd

# src for inventory_numbers.csv

visited_urls = set()
BASE_DOMAIN = "www.musikwissenschaft.uni-wuerzburg.de"
BASE_PATH = "https://www.musikwissenschaft.uni-wuerzburg.de/musikinstrumente/bestand/inventarliste/"
scraped_text = []

def scrape(url):
    if url in visited_urls:
        return
    visited_urls.add(url)
    print(url)

    r = requests.get(url, timeout=10)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    for p in soup.find_all("p"):
        text = p.get_text(strip=True, separator=";")
        print(text)
        scraped_text.append(text)

    for tag in soup.find_all("a", href=True):

        next_url = urljoin(url, tag["href"])

    if (
        urlparse(next_url).netloc == BASE_DOMAIN
        and next_url.startswith(BASE_PATH)
        and next_url not in visited_urls
    ):
        scrape(next_url)

start_url = "https://www.musikwissenschaft.uni-wuerzburg.de/musikinstrumente/bestand/inventarliste/"
scrape(start_url)

with open("inventory_numbers.csv", "w", encoding="utf-8", newline="") as f:
    csv.writer(f, delimiter=";").writerows([entry.lstrip(", ") for entry in line.split(";", 2)] for line in scraped_text)