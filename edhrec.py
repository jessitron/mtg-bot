#!/usr/bin/env python3
"""
EDHREC client for Commander deck recommendations and statistics.
"""

import urllib.parse
from typing import Dict, Any, Optional
from pyedhrec import EDHRec


class EDHRECClient:
    """Client for fetching EDHREC data using pyedhrec."""

    def __init__(self):
        self.edhrec = EDHRec()

    def get_card_data(self, card_name: str) -> Dict[str, Any]:
        """
        Get EDHREC data for a card.

        Args:
            card_name: Card name to look up

        Returns:
            Dictionary with EDHREC data including synergy cards, commander stats, etc.
        """
        result = {
            'card_name': card_name,
            'url': self._build_url(card_name)
        }

        try:
            # Try to get commander data (if this card is used as a commander)
            commander_data = self.edhrec.get_commander_data(card_name)
            if commander_data and 'num_decks_avg' in commander_data:
                result['num_decks'] = commander_data.get('num_decks_avg', 0)
                result['avg_price'] = commander_data.get('avg_price', 0)
                result['similar'] = commander_data.get('similar', [])[:5]
        except Exception:
            # Card might not be a commander
            pass

        try:
            # Get high synergy cards
            synergy_data = self.edhrec.get_high_synergy_cards(card_name)
            if synergy_data and 'High Synergy Cards' in synergy_data:
                result['synergy_cards'] = synergy_data['High Synergy Cards'][:10]
        except Exception:
            pass

        try:
            # Get card details for basic info
            details = self.edhrec.get_card_details(card_name)
            if details:
                result['legal_commander'] = details.get('legal_commander', False)
                result['salt'] = details.get('salt', 0)
        except Exception:
            pass

        return result

    def _build_url(self, card_name: str) -> str:
        """Build EDHREC URL for a card."""
        url_name = card_name.lower().replace(' ', '-').replace(',', '').replace("'", '')
        url_name = ''.join(c for c in url_name if c.isalnum() or c == '-')
        while '--' in url_name:
            url_name = url_name.replace('--', '-')
        url_name = url_name.strip('-')
        return f"https://edhrec.com/cards/{url_name}"


def format_deck_info(data: Dict[str, Any]) -> str:
    """Format EDHREC data into a readable string."""
    lines = []

    card_name = data.get('card_name', 'Unknown')
    url = data.get('url', 'N/A')

    lines.append(f"=== EDHREC Data for {card_name} ===\n")

    # Commander stats (if applicable)
    if 'num_decks' in data:
        num_decks = data.get('num_decks', 0)
        avg_price = data.get('avg_price', 0)
        lines.append(f"As Commander: {num_decks} decks (avg ${avg_price})")

    # Salt score
    if 'salt' in data:
        salt = data.get('salt', 0)
        lines.append(f"Salt Score: {salt:.2f}")

    # High synergy cards
    if 'synergy_cards' in data and data['synergy_cards']:
        lines.append("\nHigh Synergy Cards:")
        for card in data['synergy_cards'][:8]:
            name = card.get('name', 'Unknown')
            synergy = card.get('synergy', 0)
            num_decks = card.get('num_decks', 0)
            lines.append(f"  • {name} ({int(synergy * 100)}% synergy, {num_decks} decks)")

    # Similar commanders
    if 'similar' in data and data['similar']:
        lines.append("\nSimilar Commanders:")
        for commander in data['similar'][:5]:
            name = commander.get('name', 'Unknown')
            lines.append(f"  • {name}")

    lines.append(f"\nMore details: {url}")

    return '\n'.join(lines)
