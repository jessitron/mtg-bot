"""
Card evaluation heuristics for determining if a card is interesting or poor.

This module provides logic to classify MTG cards as:
- "poor": Simple/weak cards that likely need better alternatives suggested
- "interesting": Complex/powerful cards worth researching usage patterns
- "unclear": Edge cases that need human judgment

The classification helps determine the next analysis step in the workflow.
"""

from typing import Dict, Any, Literal
import re

CardQuality = Literal["poor", "interesting", "unclear"]


def evaluate_card(card_data: Dict[str, Any]) -> CardQuality:
    """
    Evaluate a card to determine if it's interesting or poor quality.

    Args:
        card_data: Card dictionary from Scryfall API

    Returns:
        "poor" - Simple/weak card, suggest alternatives
        "interesting" - Complex/powerful card, research usage
        "unclear" - Needs human judgment

    Decision factors:
    - Price (>$2 = interesting, <$0.50 = poor)
    - Rarity (mythic = interesting, common = poor bias)
    - Legendary status (interesting)
    - Text complexity (many abilities = interesting)
    - Unique mechanics (interesting)
    """
    score = 0
    reasons = []

    # Factor 1: Price (strongest signal)
    price = _get_price(card_data)
    if price is not None:
        if price >= 2.0:
            score += 2
            reasons.append(f"price ${price:.2f}")
        elif price >= 1.0:
            score += 1
            reasons.append(f"price ${price:.2f}")
        elif price < 0.50:
            score -= 2
            reasons.append(f"low price ${price:.2f}")
        else:
            score -= 1
            reasons.append(f"price ${price:.2f}")

    # Factor 2: Rarity
    rarity = card_data.get('rarity', '').lower()
    if rarity == 'mythic':
        score += 2
        reasons.append("mythic rare")
    elif rarity == 'rare':
        score += 1
        reasons.append("rare")
    elif rarity == 'common':
        score -= 1
        reasons.append("common")

    # Factor 3: Legendary (almost always interesting)
    type_line = card_data.get('type_line', '')
    if 'Legendary' in type_line:
        score += 2
        reasons.append("legendary")

    # Factor 4: Text complexity
    oracle_text = card_data.get('oracle_text', '')
    if oracle_text:
        # Count lines and keywords as complexity indicators
        lines = oracle_text.count('\n') + 1
        if lines >= 4:
            score += 1
            reasons.append(f"{lines} lines of text")

        # Check for unique/complex keywords
        complex_keywords = [
            'Transform', 'Flashback', 'Storm', 'Cascade', 'Dredge',
            'Living weapon', 'Suspend', 'Vanishing', 'Level up',
            'Annihilator', 'Devotion', 'Constellation', 'Landfall'
        ]
        for keyword in complex_keywords:
            if keyword.lower() in oracle_text.lower():
                score += 1
                reasons.append(f"has {keyword}")
                break

    # Factor 5: Double-faced / special card types
    if 'card_faces' in card_data and len(card_data['card_faces']) > 1:
        score += 1
        reasons.append("transform/DFC")

    # Factor 6: Is it a basic land or very simple vanilla creature?
    if _is_basic_land(card_data) or _is_vanilla_french_vanilla(card_data):
        score -= 2
        reasons.append("basic/vanilla")

    # Classification
    if score >= 3:
        result = "interesting"
    elif score <= -2:
        result = "poor"
    else:
        result = "unclear"

    return result


def evaluate_card_with_reasons(card_data: Dict[str, Any]) -> tuple[CardQuality, list[str]]:
    """
    Evaluate a card and return both the classification and reasoning.

    Args:
        card_data: Card dictionary from Scryfall API

    Returns:
        Tuple of (classification, list of reason strings)
    """
    score = 0
    reasons = []

    # Same logic as evaluate_card but tracking reasons
    price = _get_price(card_data)
    if price is not None:
        if price >= 2.0:
            score += 2
            reasons.append(f"High price (${price:.2f})")
        elif price >= 1.0:
            score += 1
            reasons.append(f"Moderate price (${price:.2f})")
        elif price < 0.50:
            score -= 2
            reasons.append(f"Very low price (${price:.2f})")
        else:
            score -= 1
            reasons.append(f"Low price (${price:.2f})")

    rarity = card_data.get('rarity', '').lower()
    if rarity == 'mythic':
        score += 2
        reasons.append("Mythic rare")
    elif rarity == 'rare':
        score += 1
        reasons.append("Rare")
    elif rarity == 'common':
        score -= 1
        reasons.append("Common")

    type_line = card_data.get('type_line', '')
    if 'Legendary' in type_line:
        score += 2
        reasons.append("Legendary")

    oracle_text = card_data.get('oracle_text', '')
    if oracle_text:
        lines = oracle_text.count('\n') + 1
        if lines >= 4:
            score += 1
            reasons.append(f"Complex ({lines} lines of text)")

        complex_keywords = [
            'Transform', 'Flashback', 'Storm', 'Cascade', 'Dredge',
            'Living weapon', 'Suspend', 'Vanishing', 'Level up',
            'Annihilator', 'Devotion', 'Constellation', 'Landfall'
        ]
        for keyword in complex_keywords:
            if keyword.lower() in oracle_text.lower():
                score += 1
                reasons.append(f"Has {keyword} mechanic")
                break

    if 'card_faces' in card_data and len(card_data['card_faces']) > 1:
        score += 1
        reasons.append("Double-faced card")

    if _is_basic_land(card_data):
        score -= 2
        reasons.append("Basic land")
    elif _is_vanilla_french_vanilla(card_data):
        score -= 2
        reasons.append("Simple vanilla/french vanilla")

    if score >= 3:
        result = "interesting"
    elif score <= -2:
        result = "poor"
    else:
        result = "unclear"

    return result, reasons


def _get_price(card_data: Dict[str, Any]) -> float | None:
    """Extract USD price from card data."""
    prices = card_data.get('prices', {})
    usd = prices.get('usd')
    if usd:
        try:
            return float(usd)
        except (ValueError, TypeError):
            pass
    return None


def _is_basic_land(card_data: Dict[str, Any]) -> bool:
    """Check if card is a basic land."""
    type_line = card_data.get('type_line', '')
    return 'Basic Land' in type_line


def _is_vanilla_french_vanilla(card_data: Dict[str, Any]) -> bool:
    """
    Check if card is vanilla (no text) or french vanilla (only keyword abilities).

    French vanilla = only evergreen keywords like Flying, Haste, Trample
    """
    oracle_text = card_data.get('oracle_text', '').strip()

    # No text = vanilla
    if not oracle_text:
        return True

    # Check if only simple keywords (french vanilla)
    simple_keywords = [
        'Flying', 'First strike', 'Double strike', 'Deathtouch',
        'Haste', 'Hexproof', 'Indestructible', 'Lifelink',
        'Menace', 'Reach', 'Trample', 'Vigilance', 'Defender'
    ]

    # Split by commas and newlines
    abilities = [a.strip() for a in re.split(r'[,\n]', oracle_text)]

    # If all abilities are just keywords, it's french vanilla
    for ability in abilities:
        if not any(ability == keyword for keyword in simple_keywords):
            return False

    return True


if __name__ == "__main__":
    # Example usage
    import sys
    from scryfall import get_card_by_name, ScryfallError

    if len(sys.argv) < 2:
        print("Usage: python card_evaluator.py <card name>")
        print("Example: python card_evaluator.py 'Lightning Bolt'")
        sys.exit(1)

    card_name = " ".join(sys.argv[1:])

    try:
        card = get_card_by_name(card_name, fuzzy=True)
        result, reasons = evaluate_card_with_reasons(card)

        print(f"Card: {card['name']}")
        print(f"Evaluation: {result.upper()}")
        print(f"\nReasons:")
        for reason in reasons:
            print(f"  - {reason}")

        print(f"\nRecommended action:")
        if result == "poor":
            print("  → Suggest better alternatives")
        elif result == "interesting":
            print("  → Research format usage and deck archetypes")
        else:
            print("  → Ask user for guidance")

    except ScryfallError as e:
        print(f"Error: {e}")
        sys.exit(1)
