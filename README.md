# MTG Bot - Magic: The Gathering Deck Planning Tools

Tools for analyzing Magic: The Gathering cards and building decks programmatically.

## Overview

This project provides Python tools for working with MTG card data via the [Scryfall API](https://scryfall.com). Scryfall is the most widely-used MTG card database in the community, providing comprehensive card information, images, pricing, and legality data.

## Features

### Current Capabilities

- **Card Lookup by Name**: Search for cards using exact or fuzzy name matching
- **Card Information**: Access comprehensive card data including:
  - Mana cost, type, oracle text
  - Power/toughness, loyalty
  - Set information and rarity
  - Format legalities
  - Pricing data
  - Card images (multiple sizes)
- **Advanced Search**: Query cards using Scryfall's powerful search syntax
- **Rate Limiting**: Built-in rate limiting to respect API guidelines

## Setup

### Prerequisites

- Python 3.7+
- pip

### Installation

1. Clone this repository
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Command Line

Look up a card by name:

```bash
source venv/bin/activate
python scryfall.py "Lightning Bolt"
```

Output:
```
Name: Lightning Bolt
Mana Cost: {R}
Type: Instant
Text: Lightning Bolt deals 3 damage to any target.
Rarity: Uncommon
Set: Ravnica: Clue Edition (CLU)
```

### Python Module

Import and use in your own scripts:

```python
from scryfall import get_card_by_name, search_cards, format_card_for_display

# Look up a specific card (exact match)
card = get_card_by_name("Lightning Bolt")
print(f"{card['name']} costs {card['mana_cost']}")
print(f"Oracle text: {card['oracle_text']}")

# Fuzzy search (useful for partial names)
card = get_card_by_name("bolt", fuzzy=True)

# Advanced search using Scryfall syntax
results = search_cards("c:red pow=3")  # Red cards with power 3
for card in results['data']:
    print(format_card_for_display(card))
    print("---")

# Filter by type and mana cost
results = search_cards("t:creature cmc<=2")  # Creatures with CMC 2 or less
```

### Available Functions

#### `get_card_by_name(name, fuzzy=False)`

Look up a single card by name.

**Parameters:**
- `name` (str): Card name to search for
- `fuzzy` (bool): If True, uses fuzzy matching (e.g., "bolt" finds "Lightning Bolt")

**Returns:** Dictionary with complete card data

**Raises:** `ScryfallError` if card not found

#### `search_cards(query, page=1, unique="cards")`

Search for multiple cards using Scryfall's search syntax.

**Parameters:**
- `query` (str): Search query using Scryfall syntax
- `page` (int): Page number for pagination (175 cards per page)
- `unique` (str): How to handle duplicates: "cards", "art", or "prints"

**Returns:** Dictionary containing:
- `data`: List of card objects
- `has_more`: Boolean indicating more results exist
- `next_page`: URL for next page (if applicable)
- `total_cards`: Total number of matching cards

**Search Syntax Examples:**
- `"c:red pow=3"` - Red cards with power 3
- `"t:creature cmc<=2"` - Creatures with CMC 2 or less
- `"lightning"` - Any card with "lightning" in name or text
- `"f:modern t:artifact"` - Artifacts legal in Modern

Full syntax guide: https://scryfall.com/docs/syntax

#### `format_card_for_display(card)`

Format card data into a readable string.

**Parameters:**
- `card` (dict): Card dictionary from Scryfall API

**Returns:** Formatted string with key card information

### Card Data Structure

The API returns comprehensive card data. Key fields include:

```python
{
    "name": "Lightning Bolt",
    "mana_cost": "{R}",
    "cmc": 1.0,
    "type_line": "Instant",
    "oracle_text": "Lightning Bolt deals 3 damage to any target.",
    "colors": ["R"],
    "color_identity": ["R"],
    "rarity": "uncommon",
    "set": "clu",
    "set_name": "Ravnica: Clue Edition",
    "image_uris": {
        "small": "https://...",
        "normal": "https://...",
        "large": "https://...",
        "png": "https://...",
        "art_crop": "https://...",
        "border_crop": "https://..."
    },
    "legalities": {
        "standard": "not_legal",
        "modern": "legal",
        "legacy": "legal",
        "commander": "legal",
        ...
    },
    "prices": {
        "usd": "0.25",
        "usd_foil": "1.50",
        ...
    },
    # ... many more fields
}
```

## API Rate Limits

The Scryfall API requests 50-100ms delay between requests (~10 requests/second). The module includes automatic rate limiting to respect these guidelines.

## Future Plans

- Deck building and validation tools
- Mana curve analysis
- Card synergy detection
- Deck archetype classification
- Export to various formats (Arena, MTGO, paper lists)

## Resources

- [Scryfall API Documentation](https://scryfall.com/docs/api)
- [Scryfall Search Syntax](https://scryfall.com/docs/syntax)
- [Official MTG Gatherer Database](https://gatherer.wizards.com)

## License

This project uses the Scryfall API. Please review their [API Terms](https://scryfall.com/docs/api) when using this tool