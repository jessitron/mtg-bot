#!/usr/bin/env python3
"""
EDHREC client for Commander deck recommendations and statistics.
"""

import urllib.parse
from typing import Dict, Any


class EDHRECClient:
    """Client for generating EDHREC URLs and basic info."""

    def get_card_data(self, card_name: str) -> Dict[str, Any]:
        """
        Get EDHREC URL and info for a card.

        Args:
            card_name: Card name to look up

        Returns:
            Dictionary with URL and basic info
        """
        # Normalize card name for URL (lowercase, replace spaces with hyphens)
        url_name = card_name.lower().replace(' ', '-').replace(',', '').replace("'", '')
        # Remove special chars that might cause issues
        url_name = ''.join(c for c in url_name if c.isalnum() or c == '-')
        # Clean up multiple hyphens
        while '--' in url_name:
            url_name = url_name.replace('--', '-')
        url_name = url_name.strip('-')

        url = f"https://edhrec.com/cards/{url_name}"

        return {
            'card_name': card_name,
            'url': url,
            'info': [
                'Top commanders that run this card',
                'Deck themes and strategies',
                'High-synergy cards',
                'Similar alternatives'
            ]
        }


def format_deck_info(data: Dict[str, Any]) -> str:
    """Format EDHREC data into a readable string."""
    lines = []

    card_name = data.get('card_name', 'Unknown')
    url = data.get('url', 'N/A')

    lines.append(f"=== EDHREC Commander Data for {card_name} ===\n")

    lines.append("Available information:")
    for info_item in data.get('info', []):
        lines.append(f"  • {info_item}")

    lines.append(f"\nVisit: {url}")
    lines.append("\nNote: Use WebFetch or visit the URL for detailed deck stats and recommendations")

    return '\n'.join(lines)
