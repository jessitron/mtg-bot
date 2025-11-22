# MTG Card Analysis and Deck Building Tools

A collection of tools for analyzing Magic: The Gathering cards and building decks. Designed to provide strategic insights, comparisons, and recommendations beyond just card data.

## Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows

# Install dependencies
pip install pyedhrec
```

The `./mtg` script automatically uses the virtual environment if it exists, otherwise falls back to system Python.

## What This Does

This project provides card lookup and analysis capabilities using the Scryfall API and EDHREC data. When you ask about a card, you'll get:

- Complete card information (text, cost, type, stats)
- Official rulings and clarifications
- Strategic analysis and opinions
- Comparisons to similar/better alternatives
- Price considerations and budget recommendations
- Format legality and deck-building context

## Tools Available

### Main Command: `./mtg`

**Look up a card by name:**
```bash
./mtg name "Lightning Bolt"
./mtg name "Sol Ring" --rulings  # Include rulings
```

**Search for cards:**
```bash
./mtg search "type:instant cmc:1 c:blue"
./mtg search "type:land produces:B produces:R" --limit 10
```

**Get rulings only:**
```bash
./mtg rulings "Delver of Secrets"
```

**Get Commander deck data from EDHREC:**
```bash
./mtg decks "Chaos Warp"
./mtg decks "Ashe, Princess of Dalmasca"
```

Returns detailed EDHREC statistics:
- Deck counts and popularity (e.g., "77 decks as commander")
- Average deck price
- Salt score (how "annoying" the card is perceived)
- High-synergy cards with synergy percentages
- Similar commanders or alternatives
- Direct link to EDHREC page for more details

**Example output:**
```
=== EDHREC Data for Ashe, Princess of Dalmasca ===

As Commander: 77 decks (avg $626)
Salt Score: 0.31

High Synergy Cards:
  • Ancient Den (47% synergy, 41 decks)
  • Voyager Quickwelder (45% synergy, 36 decks)
  • Foundry Inspector (45% synergy, 39 decks)
  • Buried Ruin (42% synergy, 40 decks)

Similar Commanders:
  • Zur the Enchanter
  • Akiri, Fearless Voyager
```

### Scryfall Search Syntax

Common search parameters:
- `type:` - Card type (instant, creature, land, etc.)
- `c:` or `color:` - Color (w, u, b, r, g)
- `cmc:` - Converted mana cost
- `power:`, `toughness:`, `loyalty:` - Stats
- `o:` or `oracle:` - Oracle text contains
- `produces:` - Mana colors the card produces

Examples:
- `type:creature power>=5 cmc<=4` - Big creatures for cheap
- `type:land o:surveil` - Lands with surveil
- `c:red type:instant o:damage` - Red damage spells

## Project Structure

- `mtg` - Executable wrapper script (use this)
- `scryfall.py` - Scryfall API client library
- `edhrec.py` - EDHREC data fetcher using pyedhrec library
- `card_lookup.py` - CLI tool implementation
- `CLAUDE.md` - Instructions for strategic card analysis
- `venv/` - Python virtual environment (not in repo)

## Design Philosophy

This tool is built to answer "Should I run this card?" not just "What does this card do?" It provides opinionated, strategic advice with concrete alternatives and comparisons.
