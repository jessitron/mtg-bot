#!/usr/bin/env python3
"""
Command-line tool for looking up Magic: The Gathering cards.
"""

import sys
import argparse
from scryfall import ScryfallClient, format_card_info, format_rulings
from edhrec import EDHRECClient, format_deck_info


def main():
    parser = argparse.ArgumentParser(description='Look up MTG cards')
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Card lookup by name
    name_parser = subparsers.add_parser('name', help='Look up a card by name')
    name_parser.add_argument('card_name', nargs='+', help='Name of the card')
    name_parser.add_argument('--exact', action='store_true', help='Require exact match')
    name_parser.add_argument('--rulings', action='store_true', help='Include rulings')

    # Card search
    search_parser = subparsers.add_parser('search', help='Search for cards')
    search_parser.add_argument('query', nargs='+', help='Search query')
    search_parser.add_argument('--limit', type=int, default=10, help='Max results to show')

    # Rulings lookup
    rulings_parser = subparsers.add_parser('rulings', help='Get rulings for a card')
    rulings_parser.add_argument('card_name', nargs='+', help='Name of the card')

    # EDHREC deck data
    decks_parser = subparsers.add_parser('decks', help='Get EDHREC Commander deck data')
    decks_parser.add_argument('card_name', nargs='+', help='Name of the card')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    client = ScryfallClient()

    try:
        if args.command == 'name':
            card_name = ' '.join(args.card_name)
            card = client.get_card_by_name(card_name, exact=args.exact)
            print(format_card_info(card))

            if args.rulings:
                print("\n" + "="*60)
                rulings = client.get_rulings(card['id'])
                print(format_rulings(rulings))

        elif args.command == 'search':
            query = ' '.join(args.query)
            results = client.search_cards(query)

            if results.get('total_cards', 0) == 0:
                print("No cards found.")
                return 0

            print(f"Found {results['total_cards']} card(s)\n")

            cards = results.get('data', [])
            for i, card in enumerate(cards[:args.limit], 1):
                print(f"{i}. {card['name']} {card.get('mana_cost', '')}")
                print(f"   {card.get('type_line', '')}")
                if i < len(cards[:args.limit]):
                    print()

        elif args.command == 'rulings':
            card_name = ' '.join(args.card_name)
            card = client.get_card_by_name(card_name, exact=False)
            print(f"Rulings for: {card['name']}\n")
            rulings = client.get_rulings(card['id'])
            print(format_rulings(rulings))

        elif args.command == 'decks':
            card_name = ' '.join(args.card_name)
            edhrec_client = EDHRECClient()
            deck_data = edhrec_client.get_card_data(card_name)
            print(format_deck_info(deck_data))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
