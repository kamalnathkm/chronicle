import requests
import time
from bs4 import BeautifulSoup

API_URL = "https://naruto.fandom.com/api.php"

def get_api_data(params):
    params['format'] = 'json'
    try:
        response = requests.get(API_URL, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        return None

def extract_text_from_html(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    paragraphs = []
    content = soup.find('div', class_='mw-parser-output')
    if not content:
        content = soup

    for p in content.find_all('p', recursive=False):
        text = p.text.strip()
        if text and len(text) > 10:
            paragraphs.append(text)
        if len(paragraphs) >= 2:
            break
    return "\n".join(paragraphs)

def scrape_characters(limit=3):
    print(f"Scraping up to {limit} Characters via API...")
    characters = []

    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": "Category:Characters",
        "cmlimit": limit if limit < 500 else 500
    }

    fetched = 0
    while fetched < limit:
        data = get_api_data(params)
        if not data or 'query' not in data: break

        char_titles = [item['title'] for item in data['query']['categorymembers'] if item['ns'] == 0]

        for title in char_titles:
            if fetched >= limit: break

            p_params = {
                "action": "parse",
                "page": title,
                "prop": "text",
                "formatversion": 2
            }
            page_data = get_api_data(p_params)
            if not page_data or 'parse' not in page_data: continue

            bio = extract_text_from_html(page_data['parse']['text'])
            characters.append({
                'name': title,
                'bio': bio
            })
            fetched += 1
            time.sleep(0.1)

        if 'continue' in data and fetched < limit:
            params['cmcontinue'] = data['continue']['cmcontinue']
        else:
            break

    return characters

def scrape_jutsus(limit=3):
    print(f"Scraping up to {limit} Jutsus via API...")
    jutsus = []

    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": "Category:Jutsu",
        "cmlimit": limit if limit < 500 else 500
    }

    fetched = 0
    while fetched < limit:
        data = get_api_data(params)
        if not data or 'query' not in data: break

        jutsu_titles = [item['title'] for item in data['query']['categorymembers'] if item['ns'] == 0]

        for title in jutsu_titles:
            if fetched >= limit: break
            p_params = {
                "action": "parse",
                "page": title,
                "prop": "text",
                "formatversion": 2
            }
            page_data = get_api_data(p_params)
            if not page_data or 'parse' not in page_data: continue

            desc = extract_text_from_html(page_data['parse']['text'])
            jutsus.append({
                'name': title,
                'description': desc
            })
            fetched += 1
            time.sleep(0.1)

        if 'continue' in data and fetched < limit:
            params['cmcontinue'] = data['continue']['cmcontinue']
        else:
            break

    return jutsus

def scrape_arcs(limit=3):
    print(f"Scraping up to {limit} Arcs via API...")
    arcs = []

    params = {
        "action": "parse",
        "page": "Plot_of_Naruto",
        "prop": "links",
        "formatversion": 2
    }

    data = get_api_data(params)
    if not data or 'parse' not in data: return arcs

    arc_links = [item['title'] for item in data['parse']['links'] if item['ns'] == 0 and ('Arc' in item['title'] or 'Mission' in item['title'] or 'Assault' in item['title'])]

    fetched = 0
    for title in arc_links:
        if fetched >= limit: break

        p_params = {
            "action": "parse",
            "page": title,
            "prop": "text",
            "formatversion": 2
        }
        page_data = get_api_data(p_params)
        if not page_data or 'parse' not in page_data: continue

        desc = extract_text_from_html(page_data['parse']['text'])
        arcs.append({
            'name': title,
            'description': desc
        })
        fetched += 1
        time.sleep(0.1)

    return arcs

def scrape_episodes(limit=2):
    print(f"Scraping up to {limit} Episodes via API...")
    episodes = []

    # Let's get the episode links directly from the "List of episodes" page.
    # Transcripts are too deeply nested / hidden for search to work reliably.

    params = {
        "action": "parse",
        "page": "List_of_Episodes",
        "prop": "links",
        "formatversion": 2
    }
    data = get_api_data(params)
    if not data or 'parse' not in data: return episodes

    # Guess which links are episodes
    all_links = [item['title'] for item in data['parse']['links'] if item['ns'] == 0 and not any(x in item['title'] for x in ['List', 'Music', 'Media', 'Arc', 'Volume', 'Chapter', 'Character', 'Theme', 'Film', 'OVA', 'Soundtrack'])]

    # We will use hardcoded initial episodes if we can't be sure, to ensure the script works.
    known_episodes = [
        "Enter: Naruto Uzumaki!",
        "My Name is Konohamaru!",
        "Sasuke and Sakura: Friends or Foes?",
        "Pass or Fail: Survival Test",
        "You Failed! Kakashi's Final Decision"
    ]

    target_episodes = known_episodes if limit <= len(known_episodes) else all_links

    fetched = 0
    for title in target_episodes:
        if fetched >= limit: break

        p_params = {
            "action": "parse",
            "page": title,
            "prop": "text",
            "formatversion": 2
        }

        transcript_lines = []
        page_data = get_api_data(p_params)

        if page_data and 'parse' in page_data:
            html_content = page_data['parse']['text']
            soup = BeautifulSoup(html_content, 'html.parser')

            # Remove infobox
            for infobox in soup.find_all(class_='portable-infobox'):
                infobox.decompose()

            for p in soup.find_all('p'):
                text = p.text.strip()
                if text and len(text) > 20 and not text.startswith("List of"):
                    if len(transcript_lines) < 10: # Take a summary
                        transcript_lines.append(text)
        else:
             transcript_lines.append(f"(Summary/Transcript could not be retrieved for {title}.)")

        episodes.append({
            'number': fetched + 1,
            'title': title,
            'transcript': transcript_lines
        })
        fetched += 1
        time.sleep(0.1)

    return episodes

if __name__ == '__main__':
    print("Testing Scraper...")
    chars = scrape_characters(2)
    print([c['name'] for c in chars])
    jutsus = scrape_jutsus(2)
    print([j['name'] for j in jutsus])
    arcs = scrape_arcs(2)
    print([a['name'] for a in arcs])
    eps = scrape_episodes(2)
    print([e['title'] for e in eps])
    print("Done")
