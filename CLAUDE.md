# MTG Bot - Agent Instructions

## Magic: The Gathering card analysis

When analyzing MTG cards:
1. Look up the card using Scryfall API (https://api.scryfall.com/cards/named?fuzzy=CARD_NAME)
2. Provide basic card details (type, mana cost, abilities, rarity, price)
3. When asked about usage or quality, also provide:
   - **When to use it**: Contexts where this card makes sense (budget, limited, casual, competitive)
   - **Strictly better alternatives**: Cards that do the same thing but better (e.g., for tapped duals: shock lands, fast lands, check lands, pain lands)
   - **Similar cards with different tradeoffs**: Cards at similar power level but with different upsides (e.g., for tapped duals: Temple scry lands, gain life lands, cycling lands)
