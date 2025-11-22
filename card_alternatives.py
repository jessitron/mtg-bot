"""
Card alternative finder for suggesting better options.

Given a card (typically a poor/suboptimal one), this module finds:
- Strictly better alternatives (same effect, better cost/stats)
- Similar cards with different tradeoffs
- Budget vs competitive options

Uses Scryfall search API to find alternatives based on:
- Card type and colors
- Mana cost range
- Similar effects/keywords
"""

from typing import Dict, Any, List
from scryfall import search_cards, get_card_by_name, ScryfallError
import re


def find_alternatives(card_data: Dict[str, Any], max_results: int = 5) -> Dict[str, List[Dict[str, Any]]]:
    """
    Find alternative cards that might be better than the given card.

    Args:
        card_data: Card dictionary from Scryfall API
        max_results: Maximum number of alternatives per category

    Returns:
        Dictionary with keys:
        - "strictly_better": Cards that do the same thing but better
        - "similar_tradeoffs": Cards at similar power level with different upsides
        - "competitive_staples": Tournament-playable cards in this role
    """
    alternatives = {
        "strictly_better": [],
        "similar_tradeoffs": [],
        "competitive_staples": []
    }

    card_type = card_data.get('type_line', '')
    colors = card_data.get('colors', [])
    cmc = card_data.get('cmc', 0)
    oracle_text = card_data.get('oracle_text', '').lower()

    # Build search query based on card characteristics
    try:
        # Search for similar cards in the same color identity and type
        if 'Instant' in card_type or 'Sorcery' in card_type:
            alternatives = _find_spell_alternatives(card_data, max_results)
        elif 'Creature' in card_type:
            alternatives = _find_creature_alternatives(card_data, max_results)
        elif 'Land' in card_type:
            alternatives = _find_land_alternatives(card_data, max_results)
        elif 'Artifact' in card_type or 'Enchantment' in card_type:
            alternatives = _find_permanent_alternatives(card_data, max_results)

    except ScryfallError:
        # If search fails, return empty alternatives
        pass

    return alternatives


def _find_spell_alternatives(card_data: Dict[str, Any], max_results: int) -> Dict[str, List[Dict[str, Any]]]:
    """Find alternatives for instant/sorcery spells."""
    oracle_text = card_data.get('oracle_text', '').lower()
    colors = ''.join(card_data.get('colors', []))
    cmc = card_data.get('cmc', 0)
    card_type = card_data.get('type_line', '')

    alternatives = {
        "strictly_better": [],
        "similar_tradeoffs": [],
        "competitive_staples": []
    }

    # Determine spell category
    is_card_draw = (
        ('draw' in oracle_text and 'card' in oracle_text) or
        ('into your hand' in oracle_text) or
        ('to your hand' in oracle_text) or
        ('look at' in oracle_text and 'put' in oracle_text and 'hand' in oracle_text)
    )

    if is_card_draw:
        # Card draw/selection spell
        spell_type = 'Instant' if 'Instant' in card_type else 'Sorcery'
        query = f"t:{spell_type} o:draw c<={colors} cmc<={cmc+1} usd>0.50"
        alternatives["strictly_better"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

        # Competitive staples for card draw
        staples = ["Opt", "Consider", "Night's Whisper", "Read the Bones", "Sign in Blood", "Preordain", "Ponder"]
        alternatives["competitive_staples"] = _fetch_card_list(staples, colors, max_results)

    elif 'destroy' in oracle_text or 'exile' in oracle_text:
        # Removal spell
        spell_type = 'Instant' if 'Instant' in card_type else 'Sorcery'
        query = f"t:{spell_type} (o:destroy or o:exile) c<={colors} cmc<={cmc+1} usd>0.50"
        alternatives["strictly_better"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

        # Competitive removal
        staples = ["Fatal Push", "Path to Exile", "Swords to Plowshares", "Doom Blade", "Murder", "Go for the Throat"]
        alternatives["competitive_staples"] = _fetch_card_list(staples, colors, max_results)

    elif 'damage' in oracle_text:
        # Burn spell
        spell_type = 'Instant' if 'Instant' in card_type else 'Sorcery'
        query = f"t:{spell_type} o:damage c<={colors} cmc<={cmc+1} usd>0.50"
        alternatives["strictly_better"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

        # Burn staples
        staples = ["Lightning Bolt", "Shock", "Lava Spike", "Skewer the Critics", "Play with Fire"]
        alternatives["competitive_staples"] = _fetch_card_list(staples, colors, max_results)

    return alternatives


def _find_creature_alternatives(card_data: Dict[str, Any], max_results: int) -> Dict[str, List[Dict[str, Any]]]:
    """Find alternatives for creatures."""
    colors = ''.join(card_data.get('colors', []))
    cmc = card_data.get('cmc', 0)
    power = card_data.get('power', '0')
    toughness = card_data.get('toughness', '0')

    alternatives = {
        "strictly_better": [],
        "similar_tradeoffs": [],
        "competitive_staples": []
    }

    try:
        # Try to find creatures with better stats at same cost
        if power.isdigit() and toughness.isdigit():
            p = int(power)
            t = int(toughness)
            query = f"t:creature c<={colors} cmc={cmc} (pow>={p} or tou>={t}) usd>0.50"
            alternatives["strictly_better"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

        # Find creatures at similar CMC
        query = f"t:creature c<={colors} cmc={cmc} usd>1.0"
        alternatives["similar_tradeoffs"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

    except (ValueError, TypeError):
        pass

    return alternatives


def _find_land_alternatives(card_data: Dict[str, Any], max_results: int) -> Dict[str, List[Dict[str, Any]]]:
    """Find alternatives for lands."""
    oracle_text = card_data.get('oracle_text', '').lower()
    colors = card_data.get('colors', [])
    produced_mana = card_data.get('produced_mana', [])

    alternatives = {
        "strictly_better": [],
        "similar_tradeoffs": [],
        "competitive_staples": []
    }

    # Check if it's a dual land
    if len(produced_mana) >= 2:
        color_query = ' or '.join([f'o:{color}' for color in produced_mana])

        # Tapped duals - suggest untapped alternatives
        if 'enters the battlefield tapped' in oracle_text or 'enters tapped' in oracle_text:
            # Strictly better: untapped duals
            staples = [
                "Hallowed Fountain", "Watery Grave", "Blood Crypt", "Stomping Ground", "Temple Garden",
                "Godless Shrine", "Steam Vents", "Overgrown Tomb", "Sacred Foundry", "Breeding Pool",
                "Savannah", "Underground Sea", "Badlands", "Taiga", "Tropical Island",
                "Scrubland", "Volcanic Island", "Bayou", "Plateau", "Tundra"
            ]
            alternatives["strictly_better"] = _fetch_card_list(staples, produced_mana, max_results)

            # Similar tradeoffs: other tapped duals with upsides
            query = f"t:land (o:tapped) ({color_query}) (o:scry or o:gain or o:cycling)"
            alternatives["similar_tradeoffs"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

    return alternatives


def _find_permanent_alternatives(card_data: Dict[str, Any], max_results: int) -> Dict[str, List[Dict[str, Any]]]:
    """Find alternatives for artifacts/enchantments."""
    colors = ''.join(card_data.get('colors', []))
    cmc = card_data.get('cmc', 0)
    card_type = card_data.get('type_line', '')

    alternatives = {
        "strictly_better": [],
        "similar_tradeoffs": [],
        "competitive_staples": []
    }

    # Search for similar permanents
    type_search = 'artifact' if 'Artifact' in card_type else 'enchantment'
    query = f"t:{type_search} c<={colors} cmc<={cmc+1} usd>1.0"
    alternatives["similar_tradeoffs"] = _search_and_filter(query, max_results, exclude_name=card_data['name'])

    return alternatives


def _search_and_filter(query: str, max_results: int, exclude_name: str = "") -> List[Dict[str, Any]]:
    """
    Search Scryfall and filter results.

    Args:
        query: Scryfall search query
        max_results: Maximum number of results
        exclude_name: Card name to exclude from results

    Returns:
        List of card dictionaries
    """
    try:
        results = search_cards(query, unique="cards")
        cards = results.get('data', [])

        # Filter out the original card
        filtered = [c for c in cards if c['name'] != exclude_name]

        # Sort by price (higher = more playable)
        filtered.sort(key=lambda c: float(c.get('prices', {}).get('usd', 0) or 0), reverse=True)

        return filtered[:max_results]
    except ScryfallError:
        return []


def _fetch_card_list(card_names: List[str], color_filter: List[str], max_results: int) -> List[Dict[str, Any]]:
    """
    Fetch a list of specific cards, filtering by colors.

    Args:
        card_names: List of card names to fetch
        color_filter: Colors to filter by (e.g., ['R', 'G'])
        max_results: Maximum number of results

    Returns:
        List of card dictionaries
    """
    cards = []
    for name in card_names:
        try:
            card = get_card_by_name(name)
            # Check if card matches color identity
            card_colors = card.get('colors', [])
            if not color_filter or any(c in color_filter for c in card_colors) or not card_colors:
                cards.append(card)
                if len(cards) >= max_results:
                    break
        except ScryfallError:
            continue

    return cards


def format_alternatives(alternatives: Dict[str, List[Dict[str, Any]]]) -> str:
    """
    Format alternatives dictionary into readable string.

    Args:
        alternatives: Dictionary from find_alternatives()

    Returns:
        Formatted string for display
    """
    output = []

    if alternatives["strictly_better"]:
        output.append("**Strictly better alternatives:**")
        for card in alternatives["strictly_better"]:
            price = card.get('prices', {}).get('usd', 'N/A')
            output.append(f"  - {card['name']} ({card['type_line']}) - ${price}")

    if alternatives["similar_tradeoffs"]:
        output.append("\n**Similar cards with different tradeoffs:**")
        for card in alternatives["similar_tradeoffs"]:
            price = card.get('prices', {}).get('usd', 'N/A')
            output.append(f"  - {card['name']} ({card['type_line']}) - ${price}")

    if alternatives["competitive_staples"]:
        output.append("\n**Competitive staples in this role:**")
        for card in alternatives["competitive_staples"]:
            price = card.get('prices', {}).get('usd', 'N/A')
            output.append(f"  - {card['name']} ({card['type_line']}) - ${price}")

    if not any(alternatives.values()):
        output.append("No clear alternatives found.")

    return "\n".join(output)


if __name__ == "__main__":
    # Example usage
    import sys
    from scryfall import get_card_by_name, ScryfallError

    if len(sys.argv) < 2:
        print("Usage: python card_alternatives.py <card name>")
        print("Example: python card_alternatives.py 'Resentful Revelation'")
        sys.exit(1)

    card_name = " ".join(sys.argv[1:])

    try:
        card = get_card_by_name(card_name, fuzzy=True)
        print(f"Finding alternatives for: {card['name']}\n")

        alternatives = find_alternatives(card, max_results=3)
        print(format_alternatives(alternatives))

    except ScryfallError as e:
        print(f"Error: {e}")
        sys.exit(1)
