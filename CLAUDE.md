# MTG Bot - Agent Instructions

## Magic: The Gathering card analysis workflow

When the user asks about an MTG card, follow this workflow:

### 1. Look up the card
Use Scryfall API: `https://api.scryfall.com/cards/named?fuzzy=CARD_NAME`

### 2. Classify the card
Run `./analyze_card.sh evaluate "CARD_NAME"` to determine if it's:
- **poor** - Simple/weak card that needs better alternatives
- **interesting** - Complex/powerful card worth researching
- **unclear** - Ask the user what they want to know

### 3. Take appropriate action

**If poor:**
- Run `./analyze_card.sh alternatives "CARD_NAME"` to find better options
- Provide:
  - **When to use it**: Contexts where this card makes sense (budget, limited, casual)
  - **Strictly better alternatives**: Cards that do the same thing but better
  - **Similar cards with different tradeoffs**: Cards at similar power level with different upsides

**If interesting:**
- Run `./analyze_card.sh usage "CARD_NAME"` to research where it's played
- If the card is used in Commander decks (not as a commander), fetch top commanders data:
  - Use WebFetch on `https://edhrec.com/cards/CARD-SLUG` with prompt: "Look for information about what commanders include this card in their decks. Find the 'Top Commanders' or similar section that shows which commanders play this card in the 99."
- Provide:
  - **When to use it**: Contexts where this card makes sense (Commander, competitive formats)
  - Commander popularity (deck counts, themes from EDHRec)
  - **Top commanders**: Which commanders include this card (if applicable)
  - Tournament presence (if any)

**If unclear:**
- Ask the user whether they want alternatives or usage analysis
