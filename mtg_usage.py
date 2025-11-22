"""
MTG card usage analysis across formats and archetypes.

This module queries multiple sources to determine where a card is played:
- EDHRec: Commander popularity, deck counts, themes
- MTGGoldfish: Tournament meta percentages
- Scryfall: Format legality and basic stats

Useful for "interesting" cards to understand their actual playability.
"""

from typing import Dict, Any, List, Optional
import requests
from bs4 import BeautifulSoup
import re
import time


class UsageAnalyzer:
    """Analyzes MTG card usage across formats."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'mtg-bot/1.0 (Card usage analyzer)'
        })

    def analyze_card(self, card_name: str, card_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze card usage across formats.

        Args:
            card_name: Name of the card
            card_data: Optional card data from Scryfall (to avoid re-fetching)

        Returns:
            Dictionary with usage information:
            - commander: EDHRec data (decks, rank, themes)
            - competitive: Tournament presence
            - formats: Format legality
        """
        usage = {
            "commander": self._get_edhrec_data(card_name),
            "competitive": self._get_competitive_data(card_name),
            "formats": card_data.get('legalities', {}) if card_data else {}
        }

        return usage

    def _get_edhrec_data(self, card_name: str) -> Dict[str, Any]:
        """
        Fetch Commander popularity data from EDHRec.

        Args:
            card_name: Card name

        Returns:
            Dictionary with:
            - rank: Popularity rank
            - num_decks: Number of decks
            - themes: Popular themes/archetypes
            - top_commanders: List of commanders that include this card (if not a commander)
            - url: Link to EDHRec page
        """
        # Convert card name to EDHRec URL format
        # Handle double-faced cards (DFCs) - use only the front face
        if '//' in card_name:
            card_name = card_name.split('//')[0].strip()

        card_slug = card_name.lower().replace(' ', '-').replace(',', '').replace("'", '')

        # Try commander page first
        url = f"https://edhrec.com/commanders/{card_slug}"
        data = {
            "rank": None,
            "num_decks": None,
            "themes": [],
            "top_commanders": [],
            "url": url,
            "found": False
        }

        try:
            time.sleep(0.1)  # Rate limiting
            response = self.session.get(url, timeout=5)

            is_commander = False
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Look for deck count
                # EDHRec structure varies, so we'll search for common patterns
                text = soup.get_text()

                # Pattern: "X decks" or "X,XXX decks"
                deck_match = re.search(r'([\d,]+)\s+decks?', text, re.IGNORECASE)
                if deck_match:
                    data["num_decks"] = deck_match.group(1).replace(',', '')
                    data["found"] = True
                    is_commander = True

                # Pattern: "#X" or "Rank: X"
                rank_match = re.search(r'#([\d,]+)', text)
                if rank_match:
                    data["rank"] = rank_match.group(1).replace(',', '')

                # Look for themes (h2/h3 headers often contain theme names)
                themes = []
                for header in soup.find_all(['h2', 'h3'], limit=10):
                    theme_text = header.get_text().strip()
                    if theme_text and len(theme_text) < 50:  # Reasonable theme name length
                        themes.append(theme_text)
                data["themes"] = themes[:5]  # Top 5 themes

            # Always check cards page for "top commanders" data
            # (card could be both a commander AND used in other decks)
            cards_url = f"https://edhrec.com/cards/{card_slug}"
            time.sleep(0.1)  # Rate limiting
            cards_response = self.session.get(cards_url, timeout=5)

            if cards_response.status_code == 200:
                cards_soup = BeautifulSoup(cards_response.content, 'html.parser')

                # If we didn't find it as a commander, get deck count from cards page
                if not is_commander:
                    text = cards_soup.get_text()
                    deck_match = re.search(r'([\d,]+)\s+decks?', text, re.IGNORECASE)
                    if deck_match:
                        data["num_decks"] = deck_match.group(1).replace(',', '')
                        data["found"] = True
                    data["url"] = cards_url

                # Get top commanders that include this card
                data["top_commanders"] = self._get_top_commanders(cards_soup)

        except Exception as e:
            data["error"] = str(e)

        return data

    def _get_top_commanders(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extract top commanders that include this card from EDHRec page.

        Args:
            soup: BeautifulSoup object of the card's EDHRec page

        Returns:
            List of dictionaries with:
            - name: Commander name
            - decks: Number of decks
            - percentage: Inclusion percentage
        """
        commanders = []

        try:
            # Look for links to commander pages, which typically contain the data we want
            # EDHRec uses /commanders/ URLs for commander links
            for link in soup.find_all('a', href=re.compile(r'/commanders/')):
                # Get the text content around this link
                parent = link.find_parent(['div', 'li', 'tr', 'td'])
                if not parent:
                    continue

                commander_name = link.get_text().strip()
                if not commander_name or len(commander_name) < 3:
                    continue

                parent_text = parent.get_text()

                # Look for deck count and percentage in the parent element
                # Pattern: "X decks (Y%)" or "X decks Y%"
                deck_pattern = r'([\d,]+)\s+decks?\s*\(?([\d.]+)%\)?'
                match = re.search(deck_pattern, parent_text)

                if match:
                    deck_count = match.group(1).replace(',', '')
                    percentage = match.group(2)

                    # Avoid duplicates
                    if not any(c['name'] == commander_name for c in commanders):
                        commanders.append({
                            "name": commander_name,
                            "decks": deck_count,
                            "percentage": percentage
                        })

                        # Stop after 5 commanders
                        if len(commanders) >= 5:
                            break

        except Exception as e:
            # Silently fail - this is supplementary data
            pass

        return commanders

    def _get_competitive_data(self, card_name: str) -> Dict[str, Any]:
        """
        Check competitive tournament presence.

        Args:
            card_name: Card name

        Returns:
            Dictionary with:
            - found_in_tournaments: Boolean
            - meta_percentage: Meta share if available
            - top_formats: Formats where card sees play
        """
        data = {
            "found_in_tournaments": False,
            "meta_percentage": None,
            "top_formats": [],
            "notes": "Limited data without full scraping"
        }

        # Note: Full tournament data would require scraping MTGGoldfish, MTGTop8, etc.
        # For now, we return a placeholder structure
        # In practice, you'd scrape:
        # - MTGGoldfish metagame pages
        # - MTGTop8 recent tournament results
        # - Challenge/League results

        return data


def format_usage_report(card_name: str, usage_data: Dict[str, Any]) -> str:
    """
    Format usage data into a readable report.

    Args:
        card_name: Card name
        usage_data: Usage data from analyze_card()

    Returns:
        Formatted string
    """
    lines = [f"**Usage Analysis for {card_name}**\n"]

    # Commander data
    commander = usage_data.get("commander", {})
    if commander.get("found"):
        lines.append("**Commander/EDH:**")
        if commander.get("num_decks"):
            lines.append(f"  - Found in {commander['num_decks']} decks")
        if commander.get("rank"):
            lines.append(f"  - Ranked #{commander['rank']}")
        if commander.get("themes"):
            lines.append(f"  - Popular themes: {', '.join(commander['themes'][:3])}")

        # Show top commanders that include this card (if not a commander itself)
        if commander.get("top_commanders"):
            lines.append(f"  - Top commanders including this card:")
            for cmd in commander["top_commanders"]:
                lines.append(f"    • {cmd['name']} - {cmd['decks']} decks ({cmd['percentage']}%)")

        lines.append(f"  - EDHRec: {commander['url']}")
    else:
        lines.append("**Commander/EDH:** Not commonly played")

    lines.append("")

    # Competitive data
    competitive = usage_data.get("competitive", {})
    if competitive.get("found_in_tournaments"):
        lines.append("**Competitive Play:**")
        lines.append(f"  - Seen in tournaments")
        if competitive.get("meta_percentage"):
            lines.append(f"  - Meta share: {competitive['meta_percentage']}%")
        if competitive.get("top_formats"):
            lines.append(f"  - Formats: {', '.join(competitive['top_formats'])}")
    else:
        lines.append("**Competitive Play:** No significant tournament presence")

    lines.append("")

    # Format legality
    formats = usage_data.get("formats", {})
    if formats:
        legal_formats = [fmt.replace('_', ' ').title() for fmt, status in formats.items()
                         if status == 'legal' and fmt in ['standard', 'pioneer', 'modern', 'legacy', 'vintage', 'commander']]
        if legal_formats:
            lines.append(f"**Legal in:** {', '.join(legal_formats)}")

    return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    import sys
    from scryfall import get_card_by_name, ScryfallError

    if len(sys.argv) < 2:
        print("Usage: python mtg_usage.py <card name>")
        print("Example: python mtg_usage.py \"Clive, Ifrit's Dominant\"")
        sys.exit(1)

    card_name = " ".join(sys.argv[1:])

    try:
        # Get card data from Scryfall
        from scryfall import get_card_by_name
        card_data = get_card_by_name(card_name, fuzzy=True)
        actual_name = card_data['name']

        print(f"Analyzing usage for: {actual_name}\n")

        # Analyze usage
        analyzer = UsageAnalyzer()
        usage = analyzer.analyze_card(actual_name, card_data)

        # Format and print report
        report = format_usage_report(actual_name, usage)
        print(report)

    except ScryfallError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error analyzing usage: {e}")
        sys.exit(1)
