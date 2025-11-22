# MTG Card Lookup Tool

## When to Use

Use `scryfall.py` to look up Magic: The Gathering card information by name.

## Usage

```python
from scryfall import get_card_by_name, search_cards

# Get card by exact name
card = get_card_by_name("Lightning Bolt")

# Access card data
card['name']          # "Lightning Bolt"
card['mana_cost']     # "{R}"
card['cmc']           # 1.0
card['type_line']     # "Instant"
card['oracle_text']   # Rules text
card['colors']        # ["R"]
card['power']         # "3" (if creature)
card['toughness']     # "3" (if creature)
card['legalities']    # {"standard": "legal", ...}
card['image_uris']    # {"normal": "https://...", ...}
card['prices']        # {"usd": "0.25", ...}

# Search multiple cards
results = search_cards("c:red pow=3")
for card in results['data']:
    # process each card
```

## Search Syntax

- `"c:red"` - Color
- `"t:creature"` - Type
- `"pow=3"` - Power
- `"cmc<=2"` - Mana value
- `"f:modern"` - Format legality

Syntax guide: https://scryfall.com/docs/syntax