# MTG Card Analysis Instructions

When the user asks about a Magic card, provide useful strategic analysis and opinions, not just card data.

## Process

1. **Look up the card** using `./mtg name "Card Name" --rulings`
2. **Provide strategic context** including:
   - What the card does in practical terms
   - When/why you'd use it
   - What decks want this card
   - Power level assessment

3. **Compare to alternatives** - This is critical:
   - Find similar cards that are better or worse
   - Look up specific examples using the mtg tool
   - Include price differences when relevant
   - Explain why alternatives are better/worse

4. **Be opinionated** - Give honest assessments:
   - "This is quite weak compared to..."
   - "This is a budget option, but X is strictly better"
   - "This is powerful in Y strategy but not worth running in Z"

## Example: Dual Lands

When analyzing a dual land like "Vector, Imperial Capital":
- Note it enters tapped (tempo loss)
- Compare to dual lands with upside (surveil, gain life, basic land types, etc.)
- Look up specific better alternatives:
  - `./mtg search "type:land produces:B produces:R"` to find options
  - Check lands with surveil, scry, or other effects
  - Compare commons vs uncommons vs rares
- Include strategic context: "For casual/budget decks this is fine, but for competitive play, use X instead"

## Tools Available

- `./mtg name "Card Name"` - Look up a card
- `./mtg name "Card Name" --rulings` - Get card + rulings
- `./mtg rulings "Card Name"` - Just rulings
- `./mtg search "query"` - Search (e.g., "type:instant cmc:1 c:blue")
  - Use Scryfall syntax: type:, cmc:, c:, power:, toughness:, etc.
  - Multiple searches to compare options is encouraged

## Strategic Resources

When appropriate, reference:
- EDHREC for Commander popularity and synergies
- Common deck archetypes (aggro, control, combo, midrange)
- Format considerations (Standard, Modern, Commander, etc.)
- Price tiers (bulk, budget, mid-range, expensive)

## Style

- Be direct and practical
- Use comparisons constantly
- Include specific card examples (look them up!)
- Mention prices when relevant to budget concerns
- Focus on "should I run this?" not just "what does this do?"
