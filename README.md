# MTG Card Analysis Tools

Tools for analyzing Magic: The Gathering cards with automated workflow.

## Quick Start

```bash
# Activate virtual environment
source venv/bin/activate

# Analyze any card
./analyze_card.sh evaluate "Lightning Bolt"
./analyze_card.sh alternatives "Resentful Revelation"
./analyze_card.sh usage "Clive, Ifrit's Dominant"
```

## Tools

### `analyze_card.sh` - Main Wrapper
Convenient interface for all analysis tools.

```bash
./analyze_card.sh evaluate <card name>      # Classify as poor/interesting/unclear
./analyze_card.sh alternatives <card name>  # Find better options
./analyze_card.sh usage <card name>         # Research format usage
```

### `scryfall.py` - Card Lookup
Look up MTG card information from Scryfall API.

```python
from scryfall import get_card_by_name, search_cards

# Get card by exact/fuzzy name
card = get_card_by_name("Lightning Bolt")
card = get_card_by_name("bolt", fuzzy=True)

# Access card data
card['name']          # "Lightning Bolt"
card['mana_cost']     # "{R}"
card['cmc']           # 1.0
card['type_line']     # "Instant"
card['oracle_text']   # Rules text
card['colors']        # ["R"]
card['legalities']    # {"standard": "legal", ...}
card['prices']        # {"usd": "0.25", ...}

# Search multiple cards
results = search_cards("c:red pow=3")
```

**Search Syntax:**
- `c:red` - Color
- `t:creature` - Type
- `pow=3` - Power
- `cmc<=2` - Mana value
- `f:modern` - Format legality

Full syntax: https://scryfall.com/docs/syntax

### `card_evaluator.py` - Card Classification
Classifies cards as poor, interesting, or unclear based on:
- Price (high = interesting, low = poor)
- Rarity (mythic = interesting, common = poor)
- Complexity (legendary, DFC, complex text = interesting)
- Simplicity (vanilla, basic land = poor)

```bash
python card_evaluator.py "Resentful Revelation"
# Output: POOR → Suggest alternatives

python card_evaluator.py "Clive, Ifrit's Dominant"
# Output: INTERESTING → Research usage
```

### `card_alternatives.py` - Find Better Cards
For poor/suboptimal cards, finds:
- **Strictly better**: Same effect, better cost/stats
- **Similar tradeoffs**: Different upsides at similar power
- **Competitive staples**: Tournament-playable alternatives

Handles: spells (draw/removal/burn), creatures, lands, artifacts/enchantments

```bash
python card_alternatives.py "Resentful Revelation"
```

### `mtg_usage.py` - Format Usage Analysis
For interesting cards, researches:
- **Commander/EDH**: Deck counts, popularity rank, themes, top commanders that include this card (via EDHRec scraping)
- **Competitive**: Tournament presence (placeholder for future)
- **Format legality**: Standard, Modern, Legacy, etc.

```bash
python mtg_usage.py "Clive, Ifrit's Dominant"
```

**Note**: EDHRec uses client-side rendering, making "top commanders" extraction challenging. The full Claude Code workflow supplements this with WebFetch for complete data.

## Workflow

The automated workflow when analyzing a card:

1. **Lookup** card via Scryfall API
2. **Evaluate** to classify as poor/interesting/unclear
3. **Act**:
   - Poor → Find better alternatives
   - Interesting → Research usage patterns
   - Unclear → Ask user for guidance

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Dependencies

- `requests` - HTTP client for API calls
- `beautifulsoup4` - HTML parsing for EDHRec scraping