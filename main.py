from bs4 import BeautifulSoup
import json, requests, time, pickle, os

TOPIC = "sixtynine"
KEYWORD = "cebe lunettes"

def notify(message, onclick=None):

    requests.post(f"https://ntfy.sh/{TOPIC}", 
        data=message,
        headers={"Actions": f"view, Open Vinted, {onclick}" } if onclick != None else {})

def fetch_keyword(keyword):

    # Fake to look like Firefox
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:150.0) Gecko/20100101 Firefox/150.0',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Sec-GPC': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Priority': 'u=0, i',
    }

    params = {
        'search_text': keyword,
    }

    response = requests.get('https://www.vinted.be/catalog', params=params, headers=headers)
    return response.text
    

def extract_articles(content):
    soup = BeautifulSoup(content, 'html.parser')

    articles = []
    items = soup.find_all('div', class_='feed-grid__item')

    for item in items:
        article_data = {}
        
        link_tag = item.find('a', class_='new-item-box__overlay--clickable')
        if link_tag:
            article_data['url'] = link_tag.get('href')
            article_data['description'] = link_tag.get('title')
            
        price_tag = item.find('div', class_='title-content')
        if price_tag:
            article_data['price'] = price_tag.get_text(strip=True)
            
        if article_data:
            articles.append(article_data)

    return articles

if __name__ == "__main__":
    filename = "articles.pkl"
    if os.path.exists(filename):
        with open(filename, "rb") as f:
            articles = pickle.load(f)
            print(f"Loaded {len(articles)} articles")
    else:
        articles = []
    notify(f"Le script vient de démarrer, recherche de : {KEYWORD} ...")
    while True:
        print("Fetching....")
        firstPass = len(articles) == 0
        c = fetch_keyword(KEYWORD)
        extracted_articles = extract_articles(c)
        count = 0
        for article in extracted_articles:
            if not article["url"] in articles:
                if not firstPass:
                    count += 1
                    notify(f"Found {article["description"]}", article["url"])
                articles.append(article["url"])
        print(len(articles))
        if count == 0:
            notify(f"Not any new {KEYWORD} found today...")
            
        with open("articles.pkl", "wb") as f:
            pickle.dump(articles, f)
        # Every 3 hours
        time.sleep(60*60*3)
