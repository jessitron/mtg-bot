#!/usr/bin/env python3
"""Debug script to inspect EDHRec HTML structure for commander extraction."""

import requests
from bs4 import BeautifulSoup
import sys

if len(sys.argv) < 2:
    print("Usage: python debug_edhrec.py <card-name>")
    sys.exit(1)

card_name = " ".join(sys.argv[1:])
card_slug = card_name.lower().replace(' ', '-').replace(',', '').replace("'", '')

url = f'https://edhrec.com/cards/{card_slug}'
print(f"Fetching: {url}\n")

response = requests.get(url, headers={'User-Agent': 'mtg-bot/1.0'})
soup = BeautifulSoup(response.content, 'html.parser')

# Look for sections that might contain 'Top Commanders' or similar
print("=== Looking for 'Commander' headings ===")
for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5']):
    text = heading.get_text().strip()
    if 'commander' in text.lower() or 'top' in text.lower():
        print(f'\nHeading: {text}')
        # Print the next few elements
        next_elem = heading.find_next()
        for i in range(3):
            if next_elem:
                print(f"  Next sibling {i}: {next_elem.name} - {next_elem.get_text()[:100]}")
                next_elem = next_elem.find_next_sibling()

print("\n=== Looking for commander links ===")
commander_links = soup.find_all('a', href=lambda x: x and '/commanders/' in x)
print(f"Found {len(commander_links)} commander links")
for i, link in enumerate(commander_links[:10]):
    print(f"\n{i+1}. {link.get_text().strip()}")
    print(f"   URL: {link.get('href')}")
    parent = link.find_parent(['div', 'li', 'tr', 'td'])
    if parent:
        print(f"   Parent: {parent.name}")
        print(f"   Parent text: {parent.get_text()[:150]}")

print("\n=== Looking for specific data patterns ===")
# Look for text containing commander names + deck counts + percentages
import re
text = soup.get_text()
# Pattern: Name followed by numbers, "decks", and percentage
pattern = r'([A-Z][a-z]+(?:,?\s+[A-Z][a-z\'-]+){1,5})\s+([\d,]+)\s+decks?\s+\(?([\d.]+)%'
matches = re.findall(pattern, text)
if matches:
    print("Found matches with pattern:")
    for i, match in enumerate(matches[:10]):
        print(f"  {i+1}. Name: {match[0]}, Decks: {match[1]}, %: {match[2]}")
else:
    print("No matches found with that pattern")

print("\n=== Looking for table or list structures ===")
tables = soup.find_all('table')
print(f"Found {len(tables)} tables")
for i, table in enumerate(tables[:2]):
    print(f"\nTable {i+1}:")
    rows = table.find_all('tr')[:3]
    for row in rows:
        print(f"  Row: {row.get_text()[:100]}")

print("\n=== Looking for JSON data ===")
import json
scripts = soup.find_all('script', type='application/json')
print(f"Found {len(scripts)} JSON script tags")
for script in scripts:
    script_text = script.string
    if script_text:
        try:
            data = json.loads(script_text)
            # Navigate to pageProps.data if it exists
            if 'props' in data and 'pageProps' in data['props']:
                page_data = data['props']['pageProps'].get('data', {})

                # Print available top-level keys
                print(f"\nAvailable keys in page data: {list(page_data.keys())[:20]}")

                # Look for commander-related data in panels
                if 'panels' in page_data:
                    panels = page_data['panels']
                    print(f"\nFound panels (type: {type(panels)})")

                    if isinstance(panels, dict):
                        print(f"Panel keys: {list(panels.keys())}")
                        for panel_key, panel in panels.items():
                            print(f"\n=== Panel: {panel_key} ===")
                            if isinstance(panel, dict):
                                print(f"   Keys: {list(panel.keys())}")

                                # Check if this panel contains commander data
                                if 'commanders' in panel_key.lower() or 'top' in panel_key.lower():
                                    print(f"   ** Potential commanders panel! **")

                                if 'cardlists' in panel:
                                    print(f"   Found cardlists!")
                                    cardlists = panel['cardlists']
                                    if isinstance(cardlists, list):
                                        for j, cardlist in enumerate(cardlists[:2]):
                                            header = cardlist.get('header', cardlist.get('tag', 'Unknown'))
                                            print(f"      Cardlist {j+1}: {header}")
                                            print(f"         Keys: {list(cardlist.keys())}")
                                            if 'cards' in cardlist:
                                                print(f"         Found {len(cardlist['cards'])} cards")
                                                for k, card in enumerate(cardlist['cards'][:3]):
                                                    print(f"            Card {k+1}: {card.get('name', 'Unknown')}")
                                                    print(f"            Card keys: {list(card.keys())}")
        except json.JSONDecodeError:
            pass
        except Exception as e:
            print(f"Error parsing JSON: {e}")
