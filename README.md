# MTG Card Analysis and Deck Building Tools

A collection of tools for analyzing Magic: The Gathering cards and building decks. Designed to provide strategic insights, comparisons, and recommendations beyond just card data.

## What This Does

This project provides card lookup and analysis capabilities using the Scryfall API. When you ask about a card, you'll get:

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
./mtg decks "Rhystic Study"
```

Returns EDHREC URL with info on:
- Top commanders running the card
- Deck themes and strategies
- High-synergy cards
- Similar alternatives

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
- `edhrec.py` - EDHREC URL generator for Commander deck data
- `card_lookup.py` - CLI tool implementation
- `CLAUDE.md` - Instructions for strategic card analysis

## Design Philosophy

This tool is built to answer "Should I run this card?" not just "What does this card do?" It provides opinionated, strategic advice with concrete alternatives and comparisons.
