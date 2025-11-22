#!/usr/bin/env python3
"""
Scryfall API client for Magic: The Gathering card lookups.
"""

import json
import urllib.request
import urllib.parse
import time
from typing import Optional, Dict, List, Any

API_BASE = "https://api.scryfall.com"
USER_AGENT = "MTG-Bot/1.0"
RATE_LIMIT_DELAY = 0.1  # 100ms between requests


class ScryfallClient:
    """Client for interacting with the Scryfall API."""

    def __init__(self):
        self.last_request_time = 0

    def _rate_limit(self):
        """Enforce rate limiting between requests."""
        elapsed = time.time() - self.last_request_time
        if elapsed < RATE_LIMIT_DELAY:
            time.sleep(RATE_LIMIT_DELAY - elapsed)
        self.last_request_time = time.time()

    def _make_request(self, url: str) -> Dict[str, Any]:
        """Make a request to the Scryfall API."""
        self._rate_limit()

        req = urllib.request.Request(url)
        req.add_header('User-Agent', USER_AGENT)
        req.add_header('Accept', 'application/json')

        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            try:
                error_data = json.loads(error_body)
                raise Exception(f"Scryfall API error: {error_data.get('details', error_body)}")
            except json.JSONDecodeError:
                raise Exception(f"Scryfall API error: {error_body}")

    def get_card_by_name(self, name: str, exact: bool = False) -> Dict[str, Any]:
        """
        Look up a card by name.

        Args:
            name: Card name to search for
            exact: If True, require exact match. If False, use fuzzy matching.

        Returns:
            Card data dictionary
        """
        param_name = "exact" if exact else "fuzzy"
        encoded_name = urllib.parse.quote(name)
        url = f"{API_BASE}/cards/named?{param_name}={encoded_name}"
        return self._make_request(url)

    def search_cards(self, query: str, order: str = "name",
                    unique: str = "cards", page: int = 1) -> Dict[str, Any]:
        """
        Search for cards using Scryfall syntax.

        Args:
            query: Search query (e.g., "type:instant cmc:1")
            order: Sort order (name, set, released, rarity, etc.)
            unique: Rollup strategy (cards, art, prints)
            page: Page number for pagination

        Returns:
            Search results with list of cards
        """
        encoded_query = urllib.parse.quote(query)
        url = f"{API_BASE}/cards/search?q={encoded_query}&order={order}&unique={unique}&page={page}"
        return self._make_request(url)

    def get_rulings(self, card_id: str) -> List[Dict[str, Any]]:
        """
        Get rulings for a card by its Scryfall ID.

        Args:
            card_id: Scryfall UUID for the card

        Returns:
            List of ruling dictionaries
        """
        url = f"{API_BASE}/cards/{card_id}/rulings"
        result = self._make_request(url)
        return result.get('data', [])

    def get_rulings_by_set(self, set_code: str, collector_number: str) -> List[Dict[str, Any]]:
        """
        Get rulings for a card by set code and collector number.

        Args:
            set_code: Set code (e.g., "m21")
            collector_number: Collector number

        Returns:
            List of ruling dictionaries
        """
        url = f"{API_BASE}/cards/{set_code}/{collector_number}/rulings"
        result = self._make_request(url)
        return result.get('data', [])


def format_card_info(card: Dict[str, Any]) -> str:
    """Format card data into a readable string."""
    lines = []

    # Check if this is a double-faced card or similar (card_faces array)
    card_faces = card.get('card_faces', [])

    if card_faces:
        # Format each face separately
        for i, face in enumerate(card_faces):
            if i > 0:
                lines.append("\n" + "="*60 + "\n")

            # Name and mana cost for this face
            face_name = face.get('name', 'Unknown')
            face_mana_cost = face.get('mana_cost', '')
            lines.append(f"{face_name} {face_mana_cost}")

            # Type line
            face_type_line = face.get('type_line', '')
            lines.append(face_type_line)

            # Oracle text
            face_oracle_text = face.get('oracle_text', '')
            if face_oracle_text:
                lines.append("")
                lines.append(face_oracle_text)

            # Power/Toughness or Loyalty
            if 'power' in face and 'toughness' in face:
                lines.append(f"\n{face['power']}/{face['toughness']}")
            elif 'loyalty' in face:
                lines.append(f"\nLoyalty: {face['loyalty']}")
    else:
        # Regular single-faced card
        # Name and mana cost
        name = card.get('name', 'Unknown')
        mana_cost = card.get('mana_cost', '')
        lines.append(f"{name} {mana_cost}")

        # Type line
        type_line = card.get('type_line', '')
        lines.append(type_line)

        # Oracle text
        oracle_text = card.get('oracle_text', '')
        if oracle_text:
            lines.append("")
            lines.append(oracle_text)

        # Power/Toughness or Loyalty
        if 'power' in card and 'toughness' in card:
            lines.append(f"\n{card['power']}/{card['toughness']}")
        elif 'loyalty' in card:
            lines.append(f"\nLoyalty: {card['loyalty']}")

    # Set info (same for all card types)
    set_name = card.get('set_name', '')
    rarity = card.get('rarity', '').capitalize()
    lines.append(f"\n{set_name} - {rarity}")

    # Legalities
    legalities = card.get('legalities', {})
    legal_formats = [fmt.upper() for fmt, status in legalities.items() if status == 'legal']
    if legal_formats:
        lines.append(f"Legal in: {', '.join(legal_formats)}")

    return '\n'.join(lines)


def format_rulings(rulings: List[Dict[str, Any]]) -> str:
    """Format rulings into a readable string."""
    if not rulings:
        return "No rulings found."

    lines = ["Rulings:"]
    for ruling in rulings:
        date = ruling.get('published_at', 'Unknown date')
        comment = ruling.get('comment', '')
        source = ruling.get('source', 'unknown')
        lines.append(f"\n[{date}] ({source}): {comment}")

    return '\n'.join(lines)
