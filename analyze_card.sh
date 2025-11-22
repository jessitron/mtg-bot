#!/bin/bash
# Wrapper script for card analysis tools
# Usage: ./analyze_card.sh <command> <card name>
# Commands: evaluate, alternatives, usage

set -e

# Activate virtual environment
source venv/bin/activate

case "$1" in
    evaluate)
        shift
        python card_evaluator.py "$@"
        ;;
    alternatives)
        shift
        python card_alternatives.py "$@"
        ;;
    usage)
        shift
        python mtg_usage.py "$@"
        ;;
    *)
        echo "Usage: $0 {evaluate|alternatives|usage} <card name>"
        echo ""
        echo "Examples:"
        echo "  $0 evaluate \"Lightning Bolt\""
        echo "  $0 alternatives \"Resentful Revelation\""
        echo "  $0 usage \"Clive, Ifrit's Dominant\""
        exit 1
        ;;
esac
