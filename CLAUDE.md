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
  - **Themed deck analysis**: Consider if this card fits in Commander decks that need redundancy
    - Strongly themed decks often need 8-12+ cards that do the same thing for consistency
    - Even "poor" cards can be valuable as the 6th-10th option when the deck needs depth
    - Explain what deck archetypes want this depth (aristocrats, reanimator, tribal, etc.)
    - Explain WHY those decks need multiple copies of this effect type
    - Example: "If your deck wants 10 ways to recur creatures, Fight On! could easily be in slots 7-10 alongside Ghoulcaller's Chant, Disentomb, Phyrexian Reclamation, etc."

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
