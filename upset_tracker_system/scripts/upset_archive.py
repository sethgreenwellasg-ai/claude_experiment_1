#!/usr/bin/env python3
"""
Upset Archive - Comprehensive pick storage for deep learning analysis.

This module saves the complete analysis breakdown (50+ fields) for each pick,
enabling deep pattern analysis and model optimization.

Key Features:
1. Complete factor breakdown with scores and reasoning
2. Situational context (rest, travel, schedule)
3. Team performance snapshots (L10, home/away, ATS)
4. Odds movement tracking
5. All positive/negative factors captured

Storage Structure:
- picks_archive/
  - NBA/
    - 2026-01-23/
      - Celtics_at_Lakers_20260123.json
  - NHL/
    - 2026-01-23/
      - Bruins_at_Rangers_20260123.json

Usage:
    from upset_archive import archive_pick, get_all_closed_picks

    pick_data = create_pick_archive_entry(result, game_context)
    archive_pick(pick_data)
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from collections import defaultdict


# Archive directory
ARCHIVE_BASE = os.path.join(os.path.dirname(__file__), '..', 'picks_archive')


def get_archive_dir(sport: str, date: str = None) -> str:
    """
    Get the archive directory for a given sport and date.

    Args:
        sport: 'NBA' or 'NHL'
        date: Date string (YYYY-MM-DD), defaults to today

    Returns:
        Path to archive directory
    """
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')

    archive_dir = os.path.join(ARCHIVE_BASE, sport, date)
    os.makedirs(archive_dir, exist_ok=True)

    return archive_dir


def create_pick_archive_entry(
    result: Dict,
    game_context: Dict = None,
    full_analysis: Dict = None
) -> Dict[str, Any]:
    """
    Create a comprehensive pick archive entry with 50+ fields.

    Args:
        result: The screening result dict
        game_context: Additional game context (rest days, travel, etc.)
        full_analysis: Full factor analysis breakdown

    Returns:
        Complete pick archive entry
    """
    game_context = game_context or {}
    full_analysis = full_analysis or result.get('full_analysis', {})

    # Parse odds to numeric
    odds_str = result.get('odds', '+100')
    odds_numeric = int(odds_str.replace('+', '')) if '+' in odds_str else int(odds_str)

    # Parse implied probability
    impl_prob_str = result.get('implied_prob', '50%')
    impl_prob = float(impl_prob_str.replace('%', ''))

    # Create comprehensive archive entry
    archive_entry = {
        # =====================================================================
        # PICK METADATA (7 fields)
        # =====================================================================
        'pick_metadata': {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp': datetime.now().isoformat(),
            'sport': result.get('sport', 'UNKNOWN'),
            'game': result.get('game', ''),
            'underdog': result.get('underdog', ''),
            'favorite': result.get('favorite', ''),
            'archive_version': '1.0'
        },

        # =====================================================================
        # BETTING INFO (8 fields)
        # =====================================================================
        'betting_info': {
            'underdog_odds': odds_numeric,
            'favorite_odds': game_context.get('favorite_odds', 0),
            'implied_probability': impl_prob,
            'opening_odds': game_context.get('opening_odds', odds_numeric),
            'odds_movement': game_context.get('odds_movement', 0),
            'line_direction': game_context.get('line_direction', 'stable'),  # 'steaming', 'drifting', 'stable'
            'bet_amount': 10.0,  # $10 flat bet
            'potential_payout': round(10 * (odds_numeric / 100), 2) if odds_numeric > 0 else 0
        },

        # =====================================================================
        # MODEL SCORES (6 fields)
        # =====================================================================
        'scores': {
            'composite_score': result.get('score', 50),
            'grade': result.get('grade', 'C'),
            'verdict': result.get('verdict', 'SKIP'),
            'confidence_level': _calculate_confidence(result.get('score', 50)),
            'factor_agreement': _calculate_factor_agreement(full_analysis),
            'edge_estimate': round(impl_prob - _score_to_win_prob(result.get('score', 50)), 1)
        },

        # =====================================================================
        # SITUATIONAL CONTEXT (10 fields)
        # =====================================================================
        'situational': {
            'is_underdog_home': game_context.get('is_underdog_home', False),
            'underdog_rest_days': game_context.get('underdog_rest_days', 1),
            'favorite_rest_days': game_context.get('favorite_rest_days', 1),
            'rest_advantage': game_context.get('underdog_rest_days', 1) - game_context.get('favorite_rest_days', 1),
            'is_back_to_back_underdog': game_context.get('underdog_rest_days', 1) == 0,
            'is_back_to_back_favorite': game_context.get('favorite_rest_days', 1) == 0,
            'is_3_in_4_underdog': game_context.get('is_3_in_4_underdog', False),
            'is_3_in_4_favorite': game_context.get('is_3_in_4_favorite', False),
            'travel_miles_underdog': game_context.get('travel_miles_underdog', 0),
            'timezone_change': game_context.get('timezone_change', 0)
        },

        # =====================================================================
        # TEAM PERFORMANCE SNAPSHOTS (12 fields)
        # =====================================================================
        'team_performance': {
            # Underdog metrics
            'underdog_l10_record': game_context.get('underdog_l10', '5-5'),
            'underdog_l10_wins': game_context.get('underdog_l10_wins', 5),
            'underdog_home_record': game_context.get('underdog_home_record', ''),
            'underdog_away_record': game_context.get('underdog_away_record', ''),
            'underdog_ats_record': game_context.get('underdog_ats', ''),
            'underdog_net_rating': game_context.get('underdog_net_rating', 0),

            # Favorite metrics
            'favorite_l10_record': game_context.get('favorite_l10', '5-5'),
            'favorite_l10_wins': game_context.get('favorite_l10_wins', 5),
            'favorite_home_record': game_context.get('favorite_home_record', ''),
            'favorite_away_record': game_context.get('favorite_away_record', ''),
            'favorite_ats_record': game_context.get('favorite_ats', ''),
            'favorite_net_rating': game_context.get('favorite_net_rating', 0)
        },

        # =====================================================================
        # MATCHUP CONTEXT (6 fields)
        # =====================================================================
        'matchup': {
            'net_rating_gap': game_context.get('net_rating_gap', 0),
            'season_series': game_context.get('season_series', '0-0'),
            'last_meeting_winner': game_context.get('last_meeting_winner', ''),
            'divisional_game': game_context.get('divisional', False),
            'conference_game': game_context.get('conference', True),
            'rivalry_flag': game_context.get('rivalry', False)
        },

        # =====================================================================
        # FACTOR ANALYSIS (variable - captures all factors)
        # =====================================================================
        'factor_analysis': {
            'all_positive_factors': full_analysis.get('all_positive_factors', []),
            'all_negative_factors': full_analysis.get('all_negative_factors', []),
            'key_factors_summary': result.get('key_factors', ''),
            'factor_count_positive': len(full_analysis.get('all_positive_factors', [])),
            'factor_count_negative': len(full_analysis.get('all_negative_factors', [])),
            'factor_balance': len(full_analysis.get('all_positive_factors', [])) - len(full_analysis.get('all_negative_factors', [])),
            'detailed_factors': full_analysis.get('factors', {})
        },

        # =====================================================================
        # KEY THESIS (2 fields)
        # =====================================================================
        'key_thesis': {
            'short': result.get('key_factors', ''),
            'full': _generate_thesis_narrative(result, full_analysis)
        },

        # =====================================================================
        # OUTCOME (filled after game) (8 fields)
        # =====================================================================
        'outcome': {
            'status': 'OPEN',
            'result': None,  # 'WON' or 'LOST'
            'actual_winner': None,
            'final_score': None,
            'margin': None,
            'covered_spread': None,
            'payout': None,
            'closed_at': None
        }
    }

    return archive_entry


def _calculate_confidence(score: float) -> str:
    """Calculate confidence level from score."""
    if score >= 75:
        return 'HIGH'
    elif score >= 65:
        return 'MEDIUM'
    elif score >= 55:
        return 'LOW'
    else:
        return 'VERY_LOW'


def _calculate_factor_agreement(full_analysis: Dict) -> float:
    """Calculate factor agreement percentage."""
    positive = len(full_analysis.get('all_positive_factors', []))
    negative = len(full_analysis.get('all_negative_factors', []))
    total = positive + negative

    if total == 0:
        return 50.0

    return round((positive / total) * 100, 1)


def _score_to_win_prob(score: float) -> float:
    """Estimate win probability from composite score."""
    # Simple linear mapping: 50 score = 40% win prob, 80 score = 55% win prob
    return 35 + (score - 50) * 0.5


def _generate_thesis_narrative(result: Dict, full_analysis: Dict) -> str:
    """Generate a narrative thesis from the analysis."""
    parts = []

    verdict = result.get('verdict', 'SKIP')
    score = result.get('score', 50)
    underdog = result.get('underdog', 'Underdog')

    parts.append(f"{verdict} on {underdog} (Score: {score})")

    positive = full_analysis.get('all_positive_factors', [])
    if positive:
        parts.append(f"Key strengths: {', '.join(positive[:3])}")

    negative = full_analysis.get('all_negative_factors', [])
    if negative:
        parts.append(f"Concerns: {', '.join(negative[:2])}")

    return '. '.join(parts)


def archive_pick(pick_data: Dict[str, Any]) -> str:
    """
    Save complete pick analysis to JSON archive.

    Args:
        pick_data: Complete pick archive entry

    Returns:
        Path to archived file
    """
    sport = pick_data.get('pick_metadata', {}).get('sport', 'UNKNOWN')
    date = pick_data.get('pick_metadata', {}).get('date', datetime.now().strftime('%Y-%m-%d'))
    game = pick_data.get('pick_metadata', {}).get('game', 'Unknown_Game')

    # Create filename: Team1_at_Team2_YYYYMMDD.json
    date_clean = date.replace('-', '')
    game_clean = game.replace(' @ ', '_at_').replace(' ', '_')
    filename = f"{game_clean}_{date_clean}.json"

    # Get archive directory
    archive_dir = get_archive_dir(sport, date)
    filepath = os.path.join(archive_dir, filename)

    # Add archive timestamp
    pick_data['archive_metadata'] = {
        'archived_at': datetime.now().isoformat(),
        'filepath': filepath
    }

    # Write to file
    with open(filepath, 'w') as f:
        json.dump(pick_data, f, indent=2, sort_keys=False)

    return filepath


def load_pick(sport: str, date: str, game: str) -> Dict[str, Any]:
    """
    Load a pick from archive.

    Args:
        sport: 'NBA' or 'NHL'
        date: Date string (YYYY-MM-DD)
        game: Game string (e.g., "Celtics @ Lakers")

    Returns:
        Pick data dictionary
    """
    date_clean = date.replace('-', '')
    game_clean = game.replace(' @ ', '_at_').replace(' ', '_')
    filename = f"{game_clean}_{date_clean}.json"

    archive_dir = get_archive_dir(sport, date)
    filepath = os.path.join(archive_dir, filename)

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Pick not found: {filepath}")

    with open(filepath, 'r') as f:
        return json.load(f)


def get_all_picks_for_date(date: str = None, sport: str = None) -> List[Dict]:
    """
    Get all picks for a given date.

    Args:
        date: Date string (YYYY-MM-DD), defaults to today
        sport: 'NBA', 'NHL', or None for both

    Returns:
        List of pick data dictionaries
    """
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')

    sports = [sport] if sport else ['NBA', 'NHL']
    picks = []

    for s in sports:
        archive_dir = os.path.join(ARCHIVE_BASE, s, date)
        if not os.path.exists(archive_dir):
            continue

        for filename in sorted(os.listdir(archive_dir)):
            if filename.endswith('.json'):
                filepath = os.path.join(archive_dir, filename)
                with open(filepath, 'r') as f:
                    picks.append(json.load(f))

    return picks


def get_all_closed_picks(sport: str = None, min_date: str = None) -> List[Dict]:
    """
    Get all closed picks for deep analysis.

    Args:
        sport: 'NBA', 'NHL', or None for both
        min_date: Minimum date to include (YYYY-MM-DD)

    Returns:
        List of closed pick data dictionaries
    """
    sports = [sport] if sport else ['NBA', 'NHL']
    closed_picks = []

    for s in sports:
        sport_dir = os.path.join(ARCHIVE_BASE, s)
        if not os.path.exists(sport_dir):
            continue

        # Iterate through all date directories
        for date_dir in sorted(os.listdir(sport_dir)):
            if min_date and date_dir < min_date:
                continue

            date_path = os.path.join(sport_dir, date_dir)
            if not os.path.isdir(date_path):
                continue

            # Load all picks from this date
            for filename in os.listdir(date_path):
                if filename.endswith('.json'):
                    filepath = os.path.join(date_path, filename)
                    with open(filepath, 'r') as f:
                        pick = json.load(f)

                    # Only include closed picks
                    outcome = pick.get('outcome', {})
                    if outcome.get('result') in ['WON', 'LOST']:
                        closed_picks.append(pick)

    return closed_picks


def update_pick_outcome(
    sport: str,
    date: str,
    game: str,
    outcome_data: Dict[str, Any]
) -> bool:
    """
    Update a pick's outcome data after game completion.

    Args:
        sport: 'NBA' or 'NHL'
        date: Date string (YYYY-MM-DD)
        game: Game string (e.g., "Celtics @ Lakers")
        outcome_data: Dictionary with outcome fields

    Returns:
        True if successful, False otherwise
    """
    try:
        pick = load_pick(sport, date, game)

        # Update outcome section
        pick['outcome'].update(outcome_data)
        pick['outcome']['closed_at'] = datetime.now().isoformat()

        # Calculate payout if won
        if outcome_data.get('result') == 'WON':
            odds = pick.get('betting_info', {}).get('underdog_odds', 100)
            bet = pick.get('betting_info', {}).get('bet_amount', 10)
            payout = round(bet + (bet * odds / 100), 2)
            pick['outcome']['payout'] = payout
        elif outcome_data.get('result') == 'LOST':
            pick['outcome']['payout'] = -pick.get('betting_info', {}).get('bet_amount', 10)

        # Save back
        date_clean = date.replace('-', '')
        game_clean = game.replace(' @ ', '_at_').replace(' ', '_')
        filename = f"{game_clean}_{date_clean}.json"
        archive_dir = get_archive_dir(sport, date)
        filepath = os.path.join(archive_dir, filename)

        with open(filepath, 'w') as f:
            json.dump(pick, f, indent=2, sort_keys=False)

        return True

    except Exception as e:
        print(f"Error updating pick outcome: {e}")
        return False


def get_picks_by_pattern(
    pattern_key: str,
    pattern_value: Any,
    sport: str = None
) -> List[Dict]:
    """
    Find all closed picks matching a specific pattern.

    Args:
        pattern_key: JSON path to search (e.g., 'situational.is_underdog_home')
        pattern_value: Value or callable condition to match
        sport: 'NBA', 'NHL', or None for both

    Returns:
        List of matching picks
    """
    all_picks = get_all_closed_picks(sport)
    matching = []

    for pick in all_picks:
        # Navigate nested dict path
        keys = pattern_key.split('.')
        value = pick
        try:
            for key in keys:
                value = value[key]

            # Check if matches
            if callable(pattern_value):
                if pattern_value(value):
                    matching.append(pick)
            else:
                if value == pattern_value:
                    matching.append(pick)
        except (KeyError, TypeError):
            continue

    return matching


def get_archive_stats() -> Dict[str, Any]:
    """Get statistics about the archive."""
    stats = {
        'total_picks': 0,
        'closed_picks': 0,
        'open_picks': 0,
        'by_sport': {},
        'by_verdict': defaultdict(int),
        'win_rate': 0,
        'date_range': {'earliest': None, 'latest': None}
    }

    for sport in ['NBA', 'NHL']:
        sport_dir = os.path.join(ARCHIVE_BASE, sport)
        if not os.path.exists(sport_dir):
            continue

        stats['by_sport'][sport] = {'total': 0, 'wins': 0, 'losses': 0}

        for date_dir in sorted(os.listdir(sport_dir)):
            date_path = os.path.join(sport_dir, date_dir)
            if not os.path.isdir(date_path):
                continue

            # Track date range
            if stats['date_range']['earliest'] is None or date_dir < stats['date_range']['earliest']:
                stats['date_range']['earliest'] = date_dir
            if stats['date_range']['latest'] is None or date_dir > stats['date_range']['latest']:
                stats['date_range']['latest'] = date_dir

            for filename in os.listdir(date_path):
                if filename.endswith('.json'):
                    filepath = os.path.join(date_path, filename)
                    with open(filepath, 'r') as f:
                        pick = json.load(f)

                    stats['total_picks'] += 1
                    stats['by_sport'][sport]['total'] += 1

                    verdict = pick.get('scores', {}).get('verdict', 'SKIP')
                    stats['by_verdict'][verdict] += 1

                    outcome = pick.get('outcome', {})
                    if outcome.get('result') == 'WON':
                        stats['closed_picks'] += 1
                        stats['by_sport'][sport]['wins'] += 1
                    elif outcome.get('result') == 'LOST':
                        stats['closed_picks'] += 1
                        stats['by_sport'][sport]['losses'] += 1
                    else:
                        stats['open_picks'] += 1

    # Calculate win rate
    if stats['closed_picks'] > 0:
        total_wins = sum(s['wins'] for s in stats['by_sport'].values())
        stats['win_rate'] = round((total_wins / stats['closed_picks']) * 100, 1)

    return stats


if __name__ == "__main__":
    print("Upset Archive System - Ready")
    print("\nKey functions:")
    print("- create_pick_archive_entry(result, game_context, full_analysis)")
    print("- archive_pick(pick_data)")
    print("- load_pick(sport, date, game)")
    print("- get_all_closed_picks(sport=None)")
    print("- update_pick_outcome(sport, date, game, outcome_data)")
    print("- get_picks_by_pattern(pattern_key, pattern_value)")
    print("- get_archive_stats()")

    # Show current stats
    print("\n" + "="*50)
    print("Current Archive Statistics:")
    stats = get_archive_stats()
    print(f"  Total picks: {stats['total_picks']}")
    print(f"  Closed picks: {stats['closed_picks']}")
    print(f"  Open picks: {stats['open_picks']}")
    if stats['closed_picks'] > 0:
        print(f"  Win rate: {stats['win_rate']}%")
    print(f"  Date range: {stats['date_range']['earliest']} to {stats['date_range']['latest']}")
