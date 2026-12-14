import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import csv
import re
import pandas as pd

# crawl through every item's webpage

visited_urls = set()
BASE_DOMAIN = "www.musikwissenschaft.uni-wuerzburg.de"
BASE_PATH = "https://www.musikwissenschaft.uni-wuerzburg.de/musikinstrumente/bestand/inventarliste/"
cache = {}  # cache for already scraped pages to avoid re-downloading them
session = requests.Session()  # create a session to reuse connections
rows = []  # entries for the csv


def normalize(s):
    return s.lower().replace(" ", "").replace("\xa0", "")  # "Ate 1" -> "ate1"


def scrape(url, label=""):
    if url not in cache:
        r = session.get(url, timeout=10)
        r.raise_for_status()
        cache[url] = BeautifulSoup(r.text, "html.parser")

    soup = cache[url]
    if url != start_url:  # dont write inventarliste text to file
        item_texts = []
        instruments = {} # name + description
        contains_header = False
        
        for p in soup.find_all("p", "bodytext"):  
            if p.find_parent("div", "ce-bodytext") is None: # keep only p tags that are not inside a div ce-bodytext
                item_texts.append(p.get_text())

        for div in soup.find_all("div", "ce-bodytext"):
            text = div.get_text()
            header_tag = "h3"
            children = div.find_all() 
                       
            for child in children: # flag header
                if child.name == header_tag:
                    contains_header = True

            if not contains_header:
                item_texts.append(text) 
                
            else: # group texts in div by header
                current_instrument = {"name_instrument": None, "description": item_texts}
                for child in children:
                    if child.name == header_tag: # we found a header, so we start a new group
                        current_instrument = {
                            "name_instrument": child.get_text(strip=True),
                            "description": [],
                        }
                        instruments[current_instrument["name_instrument"]] = current_instrument["description"] 
                    else:
                        # Add non-header elements to current group
                        current_instrument["description"].append(child.get_text())
                        
                contains_header = False # reset contains_header for next div         
            
        if label != "":
            full_instrument_text = []
            text_1 = ""
            for instrument_name, description in instruments.items():
                # normalized match
                if re.search(re.escape(normalize(label)) + r"(?!\d)", normalize(instrument_name)):
                    text_1 = "\n".join(description) # from list
                    break 
            
            text_2 = "\n".join(item_texts) # from list
            full_instrument_text = [text_1, text_2]  # combine the two texts into a list

            rows.append(
                    [label, url, "\n".join(full_instrument_text)]
                )  # add the url and text to the rows list
            return
        return 
        
        
    for tag in soup.select("a[href]"):

        next_url = urljoin(url, tag["href"]).split("#")[0]

        if (
            urlparse(next_url).netloc == BASE_DOMAIN
            and next_url.startswith(BASE_PATH)
            and next_url != start_url  # don't revisit the start page
        ):
            scrape(next_url, tag.get_text(strip=True))  # pass the link text as label


start_url = "https://www.musikwissenschaft.uni-wuerzburg.de/musikinstrumente/bestand/inventarliste/"
scrape(start_url)

with open("../data/items_with_labels.csv", "w", newline="", encoding="utf-8") as f:  
    w = csv.writer(f)
    w.writerow(["label", "url", "text"])
    w.writerows(rows)

# merge with inventory_numbers.csv
inventory_df = pd.read_csv("../data/inventory_numbers.csv", sep=";", encoding="utf-8", header=None, names=["id", "name", "description"])
uncleaned_df = pd.read_csv("../data/items_with_labels.csv", encoding="utf-8")

# create keys for merging 
uncleaned_df["key"] = uncleaned_df["label"].str.lower().str.replace(" ", "") # Ate 1 -> ate1
inventory_df["key"] = inventory_df["id"].str.lower().str.replace(" ", "") # Ate 1 -> ate1

# merge 
merged_df = pd.merge(inventory_df, uncleaned_df, on="key", how="left")
merged_df = merged_df.rename(columns={"id_x": "url_id", "id_y": "inventory_id", "description":"inventory_list_description"}) # rename for clarity
merged_df.drop(columns=["label"], inplace=True) # drop key column
merged_df["text"] = merged_df["text"].fillna("") # fill NaN with empty string
merged_df["text"] = merged_df["text"].str.replace(r"\n", " ", regex=True).str.strip() # replace newlines with space and strip whitespace
merged_df["text"] = merged_df["text"].str.replace(
    r"Zurück\s+zur\s+Bestandsübersicht", "", regex=True
).str.strip()
# save
merged_df.to_csv("../data/uncleaned_items_v5.csv", sep=";", encoding="utf-8", index=False, header=True)
