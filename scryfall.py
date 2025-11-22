"""
Scryfall API interface for Magic: The Gathering card lookups.

This module provides functions to query the Scryfall API for card information.
Scryfall is the most widely-used MTG card database with a developer-friendly API.

API Documentation: https://scryfall.com/docs/api
Rate Limit: ~10 requests/second (50-100ms delay recommended)

Usage:
    from scryfall import get_card_by_name, search_cards

    # Exact name lookup (fastest)
    card = get_card_by_name("Lightning Bolt")

    # Fuzzy name search
    card = get_card_by_name("bolt", fuzzy=True)

    # Advanced search
    cards = search_cards("c:red pow=3")
"""

import requests
import time
from typing import Optional, Dict, List, Any

# Base URL for Scryfall API
API_BASE = "https://api.scryfall.com"

# Rate limiting: wait at least this many seconds between requests
RATE_LIMIT_DELAY = 0.1  # 100ms = 10 requests/second


class ScryfallError(Exception):
    """Raised when Scryfall API returns an error."""
    pass


def _make_request(endpoint: str, params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """
    Make a request to the Scryfall API with rate limiting.

    Args:
        endpoint: API endpoint path (e.g., "/cards/named")
        params: Query parameters

    Returns:
        JSON response as a dictionary

    Raises:
        ScryfallError: If the API returns an error
    """
    url = f"{API_BASE}{endpoint}"
    headers = {
        "User-Agent": "mtg-bot/1.0 (Card lookup tool)",
        "Accept": "application/json"
    }

    # Respect rate limits
    time.sleep(RATE_LIMIT_DELAY)

    response = requests.get(url, params=params, headers=headers)

    if response.status_code == 404:
        raise ScryfallError(f"Card not found")
    elif response.status_code == 429:
        raise ScryfallError("Rate limit exceeded. Please slow down requests.")
    elif response.status_code != 200:
        raise ScryfallError(f"API error: {response.status_code} - {response.text}")

    return response.json()


def get_card_by_name(name: str, fuzzy: bool = False) -> Dict[str, Any]:
    """
    Look up a card by name using the Scryfall API.

    Args:
        name: Card name to search for
        fuzzy: If True, uses fuzzy matching (e.g., "bolt" finds "Lightning Bolt")
               If False, requires exact name match

    Returns:
        Dictionary containing card data with fields:
        - name: Card name
        - mana_cost: Mana cost (e.g., "{R}")
        - cmc: Converted mana cost
        - type_line: Card type (e.g., "Instant")
        - oracle_text: Current rules text
        - colors: List of colors
        - rarity: Card rarity
        - set: Set code
        - set_name: Full set name
        - image_uris: Dictionary of image URLs (small, normal, large, etc.)
        - legalities: Dictionary of format legalities
        - prices: Dictionary of prices (usd, eur, etc.)
        And many more fields...

    Raises:
        ScryfallError: If card is not found or API error occurs

    Examples:
        >>> card = get_card_by_name("Lightning Bolt")
        >>> print(f"{card['name']}: {card['mana_cost']}")
        Lightning Bolt: {R}

        >>> card = get_card_by_name("bolt", fuzzy=True)
        >>> print(card['name'])
        Lightning Bolt
    """
    param_name = "fuzzy" if fuzzy else "exact"
    params = {param_name: name}

    return _make_request("/cards/named", params)


def search_cards(query: str, page: int = 1, unique: str = "cards") -> Dict[str, Any]:
    """
    Search for cards using Scryfall's fulltext search syntax.

    Args:
        query: Search query using Scryfall syntax
               Examples:
               - "c:red pow=3" - Red cards with power 3
               - "t:creature cmc<=2" - Creatures with CMC 2 or less
               - "lightning" - Any card with "lightning" in name or text
        page: Page number for pagination (default 1, returns 175 cards/page)
        unique: How to handle duplicates:
                - "cards" (default): Remove duplicate cards
                - "art": Remove duplicate art
                - "prints": Show all printings

    Returns:
        Dictionary containing:
        - data: List of card objects
        - has_more: Boolean indicating if more results exist
        - next_page: URL for next page (if has_more is True)
        - total_cards: Total number of matching cards

    Raises:
        ScryfallError: If search fails or API error occurs

    Examples:
        >>> results = search_cards("c:red pow=3")
        >>> for card in results['data']:
        ...     print(f"{card['name']} - {card['power']}/{card['toughness']}")

    Search syntax reference: https://scryfall.com/docs/syntax
    """
    params = {
        "q": query,
        "page": str(page),
        "unique": unique
    }

    return _make_request("/cards/search", params)


def format_card_for_display(card: Dict[str, Any]) -> str:
    """
    Format card data into a readable string for display.

    Args:
        card: Card dictionary from Scryfall API

    Returns:
        Formatted string with key card information
    """
    lines = []
    lines.append(f"Name: {card['name']}")

    if 'mana_cost' in card:
        lines.append(f"Mana Cost: {card['mana_cost']}")

    lines.append(f"Type: {card['type_line']}")

    if 'oracle_text' in card:
        lines.append(f"Text: {card['oracle_text']}")

    if 'power' in card and 'toughness' in card:
        lines.append(f"P/T: {card['power']}/{card['toughness']}")

    if 'loyalty' in card:
        lines.append(f"Loyalty: {card['loyalty']}")

    lines.append(f"Rarity: {card['rarity'].title()}")
    lines.append(f"Set: {card['set_name']} ({card['set'].upper()})")

    return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    import sys

    if len(sys.argv) < 2:
        print("Usage: python scryfall.py <card name>")
        print("Example: python scryfall.py 'Lightning Bolt'")
        sys.exit(1)

    card_name = " ".join(sys.argv[1:])

    try:
        # Try exact match first
        card = get_card_by_name(card_name)
        print(format_card_for_display(card))
    except ScryfallError:
        # If exact match fails, try fuzzy
        try:
            print(f"No exact match found, trying fuzzy search...\n")
            card = get_card_by_name(card_name, fuzzy=True)
            print(format_card_for_display(card))
        except ScryfallError as e:
            print(f"Error: {e}")
            sys.exit(1)
