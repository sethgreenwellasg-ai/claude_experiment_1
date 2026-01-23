#!/usr/bin/env python3
"""
Simplified Upset Tracker - Modeled after Stock Picks Tracker

SIMPLIFICATION:
- Main Tab: Daily_Picks (just the picks + outcomes)
- Performance Tab: Model_Performance (auto-calculated win rates)
- Remove: Complex factor columns, Weights tab, Configuration tab

COLUMNS (Simplified to 18):
Date, Sport, Game, Underdog, Favorite, Odds, Implied_Prob,
Grade, Score, Verdict, Key_Factors, Status, Result,
Actual_Winner, Payout, ROI%, Days_Elapsed, Notes
"""

import sys
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

import gspread
from google.oauth2.service_account import Credentials

# Analysis logs directory
ANALYSIS_LOGS_DIR = os.path.join(os.path.dirname(__file__), '..', 'analysis_logs')

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import archive system
from upset_archive import archive_pick, create_pick_archive_entry

from upset_scorer import UpsetScorer
from game_data_fetcher import GameDataFetcher
from nhl_upset_scorer import NHLUpsetScorer
from nhl_stats_fetcher import NHLStatsFetcher

# Google Sheets setup
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

# Use the existing Underdogs spreadsheet
SPREADSHEET_ID = '1L6JCnf_e-jbrKskbwA4UUBg3cFy3fNGTJv5Y7ET5peE'
ODDS_API_KEY = '8663d6e7a3b1f714ce85cbbe6011ae26'


def get_spreadsheet():
    """Connect to Google Sheets."""
    project_creds = '/Users/sethgreenwell/Documents/Code/claude_experiment_1/google_credentials.json'
    default_creds = os.path.expanduser('~/.config/gspread/service_account.json')
    creds_path = project_creds if os.path.exists(project_creds) else default_creds
    creds = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID)


# =============================================================================
# SIMPLIFIED DAILY PICKS TAB (Like Stock Tracker)
# =============================================================================

def setup_daily_picks_sheet(spreadsheet) -> gspread.Worksheet:
    """
    Set up the Daily_Picks sheet - SIMPLE like stock tracker.

    Just 18 columns focused on what matters:
    - Pick info (date, game, odds)
    - Analysis summary (grade, score, key factors)
    - Outcome tracking (result, payout)
    """
    print("\n--- Setting up Daily_Picks sheet ---")

    try:
        picks = spreadsheet.worksheet("Daily_Picks")
        print("  Found existing Daily_Picks sheet")
        # Don't clear - preserve existing data, just update headers if needed
    except gspread.WorksheetNotFound:
        picks = spreadsheet.add_worksheet(title="Daily_Picks", rows=1000, cols=20)
        print("  Created new Daily_Picks sheet")

    # Simple headers (19 columns) - matches stock tracker simplicity
    headers = [
        # Core Info
        'Date',           # When pick was made
        'Sport',          # NBA or NHL
        'Game',           # "Away @ Home"
        'Underdog',       # Team we're betting on
        'Favorite',       # Opposing team

        # Odds
        'ML_Odds',        # +150, +200, etc
        'Implied_Prob',   # 35%, 40%, etc

        # Analysis Summary (no raw factor scores - just the verdict)
        'Grade',          # A, B, C, D, F
        'Score',          # 0-100 composite
        'Verdict',        # STRONG_BET, LEAN, SKIP
        'Key_Factors',    # "Rest advantage, clutch edge, line value"

        # Outcome Tracking (like stock tracker)
        'Status',         # OPEN, WON, LOST
        'Result',         # "Underdog Won" or "Favorite Won"
        'Actual_Winner',  # Team that won
        'Bet_Amount',     # $10 flat bet
        'Odds',           # Odds at time of result (for payout reference)
        'Payout',         # Actual dollars won/lost
        'ROI%',           # Return on investment
        'Notes'           # Any notes
    ]

    # Check if headers already exist
    existing = picks.row_values(1)
    if existing != headers:
        picks.update(values=[headers], range_name='A1:S1')
        picks.freeze(rows=1)
        picks.format('A1:S1', {
            'textFormat': {'bold': True},
            'backgroundColor': {'red': 0.2, 'green': 0.4, 'blue': 0.6},
            'textFormat': {'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}, 'bold': True}
        })
        print("  ✓ Updated headers (19 columns)")
    else:
        print("  ✓ Headers already set")

    return picks


# =============================================================================
# MODEL PERFORMANCE TAB (Auto-calculated analytics)
# =============================================================================

def setup_model_performance_sheet(spreadsheet) -> gspread.Worksheet:
    """
    Set up Model_Performance sheet - auto-calculated analytics.

    Sections:
    1. Aggregate Metrics (Win Rate, ROI, Sample Size)
    2. Performance by Grade (A, B, C breakdown)
    3. Performance by Sport (NBA vs NHL)
    4. Performance by Odds Range
    """
    print("\n--- Setting up Model_Performance sheet ---")

    try:
        perf = spreadsheet.worksheet("Model_Performance")
        print("  Found existing Model_Performance sheet")
        perf.clear()
    except gspread.WorksheetNotFound:
        perf = spreadsheet.add_worksheet(title="Model_Performance", rows=50, cols=10)
        print("  Created new Model_Performance sheet")

    today = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Build analytics layout
    data = [
        ['UPSET TRACKER - MODEL PERFORMANCE'],
        [f'Last Updated: {today}'],
        [''],

        # Section 1: Aggregate Metrics
        ['=== AGGREGATE METRICS ==='],
        ['Metric', 'Value', 'Formula'],
        ['Total Picks', '=COUNTA(Daily_Picks!A:A)-1', 'Auto'],
        ['Closed Picks', '=COUNTIF(Daily_Picks!L:L,"WON")+COUNTIF(Daily_Picks!L:L,"LOST")', 'Auto'],
        ['Wins', '=COUNTIF(Daily_Picks!L:L,"WON")', 'Auto'],
        ['Win Rate', '=IF(B8>0,B9/B8,0)', 'Closed picks basis'],
        ['Total Bet', '=SUMIF(Daily_Picks!L:L,"<>OPEN",Daily_Picks!O:O)', 'Auto'],
        ['Total Payout', '=SUM(Daily_Picks!P:P)', 'Auto'],
        ['Net P/L', '=B12-B11', 'Auto'],
        ['ROI', '=IF(B11>0,B13/B11,0)', 'Auto'],
        [''],

        # Section 2: By Grade
        ['=== PERFORMANCE BY GRADE ==='],
        ['Grade', 'Picks', 'Wins', 'Win Rate', 'Avg Odds'],
        ['A', '=COUNTIF(Daily_Picks!H:H,"A")', '', '', ''],
        ['B', '=COUNTIF(Daily_Picks!H:H,"B")', '', '', ''],
        ['C', '=COUNTIF(Daily_Picks!H:H,"C")', '', '', ''],
        ['D', '=COUNTIF(Daily_Picks!H:H,"D")', '', '', ''],
        [''],

        # Section 3: By Sport
        ['=== PERFORMANCE BY SPORT ==='],
        ['Sport', 'Picks', 'Wins', 'Win Rate', 'ROI'],
        ['NBA', '=COUNTIF(Daily_Picks!B:B,"NBA")', '', '', ''],
        ['NHL', '=COUNTIF(Daily_Picks!B:B,"NHL")', '', '', ''],
        [''],

        # Section 4: By Odds Range
        ['=== PERFORMANCE BY ODDS RANGE ==='],
        ['Range', 'Picks', 'Wins', 'Win Rate', 'Expected'],
        ['+100 to +149', '', '', '', '40-50%'],
        ['+150 to +199', '', '', '', '33-40%'],
        ['+200 to +299', '', '', '', '25-33%'],
        ['+300+', '', '', '', '<25%'],
    ]

    perf.update(values=data, range_name='A1:E35')
    perf.freeze(rows=1)

    # Format headers
    perf.format('A1:E1', {'textFormat': {'bold': True, 'fontSize': 14}})
    perf.format('A4', {'textFormat': {'bold': True}})
    perf.format('A16', {'textFormat': {'bold': True}})
    perf.format('A23', {'textFormat': {'bold': True}})
    perf.format('A29', {'textFormat': {'bold': True}})

    print("  ✓ Set up Model_Performance with auto-calculating formulas")
    return perf


# =============================================================================
# ESPN SCHEDULE FUNCTIONS (Authoritative source for game schedules)
# =============================================================================

def get_espn_nba_schedule(date: str = None) -> List[Dict]:
    """
    Fetch NBA schedule from ESPN API (authoritative source).

    Args:
        date: Date in YYYY-MM-DD format. Defaults to today.

    Returns:
        List of games with away_team, home_team, game_id
    """
    import requests

    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    date_formatted = date.replace('-', '')
    url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={date_formatted}"

    games = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            for event in data.get('events', []):
                competitors = event.get('competitions', [{}])[0].get('competitors', [])
                if len(competitors) >= 2:
                    away = next((c for c in competitors if c.get('homeAway') == 'away'), None)
                    home = next((c for c in competitors if c.get('homeAway') == 'home'), None)

                    if away and home:
                        games.append({
                            'away_team': away.get('team', {}).get('displayName', ''),
                            'home_team': home.get('team', {}).get('displayName', ''),
                            'game_id': event.get('id', ''),
                            'status': event.get('status', {}).get('type', {}).get('name', '')
                        })
            print(f"  ESPN NBA: Found {len(games)} games for {date}")
    except Exception as e:
        print(f"Error fetching ESPN NBA schedule: {e}")

    return games


def get_espn_nhl_schedule(date: str = None) -> List[Dict]:
    """
    Fetch NHL schedule from ESPN API (authoritative source).

    Args:
        date: Date in YYYY-MM-DD format. Defaults to today.

    Returns:
        List of games with away_team, home_team, game_id
    """
    import requests

    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    date_formatted = date.replace('-', '')
    url = f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard?dates={date_formatted}"

    games = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            for event in data.get('events', []):
                competitors = event.get('competitions', [{}])[0].get('competitors', [])
                if len(competitors) >= 2:
                    away = next((c for c in competitors if c.get('homeAway') == 'away'), None)
                    home = next((c for c in competitors if c.get('homeAway') == 'home'), None)

                    if away and home:
                        games.append({
                            'away_team': away.get('team', {}).get('displayName', ''),
                            'home_team': home.get('team', {}).get('displayName', ''),
                            'game_id': event.get('id', ''),
                            'status': event.get('status', {}).get('type', {}).get('name', '')
                        })
            print(f"  ESPN NHL: Found {len(games)} games for {date}")
    except Exception as e:
        print(f"Error fetching ESPN NHL schedule: {e}")

    return games


# =============================================================================
# ODDS API FUNCTIONS (For betting odds only)
# =============================================================================

def get_nba_odds() -> List[Dict]:
    """Fetch NBA odds from The Odds API."""
    import requests

    url = f"https://api.the-odds-api.com/v4/sports/basketball_nba/odds/"
    params = {
        'apiKey': ODDS_API_KEY,
        'regions': 'us',
        'markets': 'h2h',
        'oddsFormat': 'american'
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        print(f"Error fetching NBA odds: {e}")
    return []


def get_nhl_odds() -> List[Dict]:
    """Fetch NHL odds from The Odds API."""
    import requests

    url = f"https://api.the-odds-api.com/v4/sports/icehockey_nhl/odds/"
    params = {
        'apiKey': ODDS_API_KEY,
        'regions': 'us',
        'markets': 'h2h',
        'oddsFormat': 'american'
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        print(f"Error fetching NHL odds: {e}")
    return []


def normalize_team_name(name: str) -> str:
    """Normalize team name for matching between ESPN and Odds API."""
    # Common normalizations
    name = name.lower().strip()

    # Remove common suffixes/prefixes
    replacements = {
        'los angeles': 'la',
        'new york': 'ny',
        'golden state': 'gs',
        'san antonio': 'sa',
        'oklahoma city': 'okc',
        'portland trail blazers': 'trail blazers',
        'la clippers': 'clippers',
        'la lakers': 'lakers',
    }

    for old, new in replacements.items():
        name = name.replace(old, new)

    return name


def find_odds_for_game(espn_game: Dict, odds_data: List[Dict]) -> Optional[Dict]:
    """
    Find matching odds from The Odds API for an ESPN game.

    Matches by comparing team names (handles slight naming differences).
    """
    espn_away = normalize_team_name(espn_game['away_team'])
    espn_home = normalize_team_name(espn_game['home_team'])

    for odds_game in odds_data:
        odds_away = normalize_team_name(odds_game.get('away_team', ''))
        odds_home = normalize_team_name(odds_game.get('home_team', ''))

        # Check if teams match (either order due to naming variations)
        away_match = (espn_away in odds_away or odds_away in espn_away or
                      any(word in odds_away for word in espn_away.split() if len(word) > 4))
        home_match = (espn_home in odds_home or odds_home in espn_home or
                      any(word in odds_home for word in espn_home.split() if len(word) > 4))

        if away_match and home_match:
            return odds_game

    return None


def extract_underdog_from_odds(game: Dict) -> Optional[Dict]:
    """Extract underdog info from odds API game data."""
    try:
        bookmaker = game.get('bookmakers', [{}])[0]
        market = bookmaker.get('markets', [{}])[0]
        outcomes = market.get('outcomes', [])

        if len(outcomes) < 2:
            return None

        # Find underdog (positive odds or higher odds)
        team1 = outcomes[0]
        team2 = outcomes[1]

        if team1['price'] > team2['price']:
            underdog = team1
            favorite = team2
        else:
            underdog = team2
            favorite = team1

        # Only include if underdog has positive odds
        if underdog['price'] < 100:
            return None

        implied_prob = round(100 / (underdog['price'] + 100) * 100, 1)

        return {
            'away_team': game['away_team'],
            'home_team': game['home_team'],
            'underdog': underdog['name'],
            'favorite': favorite['name'],
            'underdog_odds': underdog['price'],
            'favorite_odds': favorite['price'],
            'implied_prob': implied_prob,
            'commence_time': game.get('commence_time', '')
        }
    except:
        return None


def run_nba_screening() -> List[Dict]:
    """Run NBA screening using ESPN schedule + Odds API for odds."""
    print("\n" + "="*60)
    print("NBA SCREENING (ESPN Schedule)")
    print("="*60)

    results = []

    # Step 1: Get today's games from ESPN (authoritative schedule)
    today = datetime.now().strftime("%Y-%m-%d")
    espn_games = get_espn_nba_schedule(today)

    if not espn_games:
        print("No NBA games found on ESPN for today")
        return results

    # Step 2: Get odds from The Odds API
    odds_data = get_nba_odds()
    print(f"  Odds API: Found {len(odds_data)} games with odds")

    scorer = UpsetScorer()
    fetcher = GameDataFetcher()

    # Step 3: Process each ESPN game, matching with odds
    for espn_game in espn_games:
        away_team = espn_game['away_team']
        home_team = espn_game['home_team']

        print(f"\n  Game: {away_team} @ {home_team}")

        # Find matching odds
        odds_game = find_odds_for_game(espn_game, odds_data)

        if not odds_game:
            print(f"    → No odds found, skipping")
            continue

        underdog_info = extract_underdog_from_odds(odds_game)
        if not underdog_info:
            print(f"    → No underdog (pick'em or favorite has positive odds), skipping")
            continue

        print(f"    Underdog: {underdog_info['underdog']} (+{underdog_info['underdog_odds']})")

        try:
            # Fetch game data
            game_data = fetcher.fetch_game_data(
                away_team,
                home_team,
                today
            )

            # Add odds to game data
            game_data['underdog_odds'] = underdog_info['underdog_odds']
            game_data['favorite_odds'] = underdog_info['favorite_odds']

            # Score the game
            analysis = scorer.analyze_game(game_data)
            composite = analysis.get('composite', {})

            # Determine verdict
            score = composite.get('composite_score', 50)
            grade = composite.get('grade', 'D')

            if score >= 70:
                verdict = 'STRONG_BET'
            elif score >= 60:
                verdict = 'BET'
            elif score >= 50:
                verdict = 'LEAN'
            else:
                verdict = 'SKIP'

            # Get key positive factors
            positive_factors = composite.get('positive_factors', [])
            key_factors = ', '.join(positive_factors[:3]) if positive_factors else 'None'

            # Collect all positive and negative factors from full analysis
            all_positive = composite.get('positive_factors', [])
            all_negative = composite.get('negative_factors', [])

            # Build game context for comprehensive archive
            game_context = {
                'is_underdog_home': normalize_team_name(underdog_info['underdog']) in normalize_team_name(home_team),
                'favorite_odds': underdog_info['favorite_odds'],
                'underdog_rest_days': game_data.get('underdog_rest_days', 1),
                'favorite_rest_days': game_data.get('favorite_rest_days', 1),
                'underdog_l10': game_data.get('underdog_l10', '5-5'),
                'favorite_l10': game_data.get('favorite_l10', '5-5'),
                'net_rating_gap': game_data.get('net_rating_gap', 0)
            }

            result = {
                'sport': 'NBA',
                'game': f"{away_team} @ {home_team}",
                'underdog': underdog_info['underdog'],
                'favorite': underdog_info['favorite'],
                'odds': f"+{underdog_info['underdog_odds']}",
                'implied_prob': f"{underdog_info['implied_prob']}%",
                'grade': grade,
                'score': round(score, 1),
                'verdict': verdict,
                'key_factors': key_factors,
                # Full analysis for JSON logging
                'full_analysis': {
                    'factors': analysis,
                    'all_positive_factors': all_positive,
                    'all_negative_factors': all_negative
                },
                # Game context for comprehensive archive
                'game_context': game_context
            }

            results.append(result)
            print(f"    → Grade: {result['grade']} | Score: {result['score']} | {verdict}")

        except Exception as e:
            print(f"    → Error: {e}")
            continue

    return results


def run_nhl_screening() -> List[Dict]:
    """Run NHL screening using ESPN schedule + Odds API for odds."""
    print("\n" + "="*60)
    print("NHL SCREENING (ESPN Schedule)")
    print("="*60)

    results = []

    # Step 1: Get today's games from ESPN (authoritative schedule)
    today = datetime.now().strftime("%Y-%m-%d")
    espn_games = get_espn_nhl_schedule(today)

    if not espn_games:
        print("No NHL games found on ESPN for today")
        return results

    # Step 2: Get odds from The Odds API
    odds_data = get_nhl_odds()
    print(f"  Odds API: Found {len(odds_data)} games with odds")

    scorer = NHLUpsetScorer()

    # Step 3: Process each ESPN game, matching with odds
    for espn_game in espn_games:
        away_team = espn_game['away_team']
        home_team = espn_game['home_team']

        print(f"\n  Game: {away_team} @ {home_team}")

        # Find matching odds
        odds_game = find_odds_for_game(espn_game, odds_data)

        if not odds_game:
            print(f"    → No odds found, skipping")
            continue

        underdog_info = extract_underdog_from_odds(odds_game)
        if not underdog_info:
            print(f"    → No underdog (pick'em or favorite has positive odds), skipping")
            continue

        print(f"    Underdog: {underdog_info['underdog']} (+{underdog_info['underdog_odds']})")

        try:
            # Determine if underdog is home
            is_dog_home = normalize_team_name(underdog_info['underdog']) in normalize_team_name(home_team)

            # Score the game using NHL scorer interface
            analysis = scorer.analyze_game(
                underdog=underdog_info['underdog'],
                favorite=underdog_info['favorite'],
                game_date=today,
                opening_line=underdog_info['underdog_odds'],
                current_line=underdog_info['underdog_odds'],
                is_dog_home=is_dog_home
            )

            composite = analysis.get('composite', {})

            # Determine verdict
            score = composite.get('composite_score', 50)
            grade = composite.get('grade', 'D')

            if score >= 70:
                verdict = 'STRONG_BET'
            elif score >= 60:
                verdict = 'BET'
            elif score >= 50:
                verdict = 'LEAN'
            else:
                verdict = 'SKIP'

            # Get key positive factors
            positive_factors = composite.get('positive_factors', [])
            key_factors = ', '.join(positive_factors[:3]) if positive_factors else 'None'

            # Collect all positive and negative factors from full analysis
            all_positive = composite.get('positive_factors', [])
            all_negative = composite.get('negative_factors', [])

            # Build game context for comprehensive archive
            game_context = {
                'is_underdog_home': is_dog_home,
                'favorite_odds': underdog_info['favorite_odds'],
                'underdog_rest_days': analysis.get('rest_fatigue', {}).get('underdog_rest', 1),
                'favorite_rest_days': analysis.get('rest_fatigue', {}).get('favorite_rest', 1),
            }

            result = {
                'sport': 'NHL',
                'game': f"{away_team} @ {home_team}",
                'underdog': underdog_info['underdog'],
                'favorite': underdog_info['favorite'],
                'odds': f"+{underdog_info['underdog_odds']}",
                'implied_prob': f"{underdog_info['implied_prob']}%",
                'grade': grade,
                'score': round(score, 1),
                'verdict': verdict,
                'key_factors': key_factors,
                # Full analysis for JSON logging
                'full_analysis': {
                    'factors': analysis,
                    'all_positive_factors': all_positive,
                    'all_negative_factors': all_negative
                },
                # Game context for comprehensive archive
                'game_context': game_context
            }

            results.append(result)
            print(f"    → Grade: {result['grade']} | Score: {result['score']} | {verdict}")

            # Delay to avoid rate limiting
            import time
            time.sleep(1)

        except Exception as e:
            print(f"    → Error: {e}")
            continue

    return results


def log_picks_to_sheet(sheet: gspread.Worksheet, results: List[Dict]) -> int:
    """Log picks to Daily_Picks sheet."""
    if not results:
        return 0

    today = datetime.now().strftime("%Y-%m-%d")

    # Get existing data to check for duplicates
    existing = sheet.get_all_values()
    existing_games = set()
    for row in existing[1:]:  # Skip header
        if len(row) >= 3:
            existing_games.add(f"{row[0]}_{row[2]}")  # Date_Game

    # Prepare rows
    rows_to_add = []
    for r in results:
        game_key = f"{today}_{r['game']}"
        if game_key in existing_games:
            print(f"  Skipping duplicate: {r['game']}")
            continue

        row = [
            today,
            r['sport'],
            r['game'],
            r['underdog'],
            r['favorite'],
            r['odds'],
            r['implied_prob'],
            r['grade'],
            r['score'],
            r['verdict'],
            r['key_factors'],
            'OPEN',  # Status
            '',      # Result
            '',      # Actual_Winner
            '$10',   # Bet_Amount - $10 flat bet
            '',      # Odds (for payout reference)
            '',      # Payout
            '',      # ROI%
            ''       # Notes
        ]
        rows_to_add.append(row)

    if rows_to_add:
        # Append to sheet
        sheet.append_rows(rows_to_add, value_input_option='USER_ENTERED')
        print(f"\n✓ Added {len(rows_to_add)} picks to Daily_Picks")

    return len(rows_to_add)


def save_analysis_to_json(results: List[Dict]) -> str:
    """
    Save full analysis breakdown to JSON for deep analysis later.

    Args:
        results: List of pick results with full_analysis included

    Returns:
        Path to the saved JSON file
    """
    today = datetime.now().strftime("%Y-%m-%d")
    filename = f"picks_{today}.json"
    filepath = os.path.join(ANALYSIS_LOGS_DIR, filename)

    # Prepare data for JSON (remove non-serializable items, keep full analysis)
    picks_data = []
    for r in results:
        pick = {
            'date': today,
            'sport': r['sport'],
            'game': r['game'],
            'underdog': r['underdog'],
            'favorite': r['favorite'],
            'odds': r['odds'],
            'implied_prob': r['implied_prob'],
            'grade': r['grade'],
            'score': r['score'],
            'verdict': r['verdict'],
            'key_factors': r['key_factors'],
            'all_positive_factors': r.get('full_analysis', {}).get('all_positive_factors', []),
            'all_negative_factors': r.get('full_analysis', {}).get('all_negative_factors', []),
            'factor_scores': {},
            'result': None,  # To be updated after game
            'actual_winner': None
        }

        # Extract individual factor scores from full analysis
        full_analysis = r.get('full_analysis', {}).get('factors', {})
        for factor_name, factor_data in full_analysis.items():
            if isinstance(factor_data, dict) and 'score' in factor_data:
                pick['factor_scores'][factor_name] = {
                    'score': factor_data.get('score'),
                    'factors': factor_data.get('factors', [])
                }

        picks_data.append(pick)

    # Check if file exists and merge with existing data
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                existing_data = json.load(f)
            # Avoid duplicates by game key
            existing_games = {p['game'] for p in existing_data}
            for pick in picks_data:
                if pick['game'] not in existing_games:
                    existing_data.append(pick)
            picks_data = existing_data
        except:
            pass  # If file is corrupted, overwrite

    # Save to JSON
    os.makedirs(ANALYSIS_LOGS_DIR, exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(picks_data, f, indent=2, default=str)

    print(f"\n✓ Saved full analysis to {filepath}")
    return filepath


def display_summary(results: List[Dict]):
    """Display screening summary."""
    print("\n" + "="*60)
    print("SCREENING SUMMARY")
    print("="*60)

    # Sort by score descending
    sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)

    print(f"\nTotal Games: {len(results)}")
    print(f"  NBA: {len([r for r in results if r['sport'] == 'NBA'])}")
    print(f"  NHL: {len([r for r in results if r['sport'] == 'NHL'])}")

    # Top opportunities
    bets = [r for r in sorted_results if r['verdict'] in ['STRONG_BET', 'BET']]
    leans = [r for r in sorted_results if r['verdict'] == 'LEAN']

    if bets:
        print(f"\n🎯 TOP OPPORTUNITIES ({len(bets)} bets):")
        for r in bets:
            print(f"  [{r['sport']}] {r['underdog']} {r['odds']} - Grade {r['grade']} ({r['score']})")
            print(f"       Key: {r['key_factors']}")

    if leans:
        print(f"\n➖ LEANS ({len(leans)} games):")
        for r in leans[:5]:
            print(f"  [{r['sport']}] {r['underdog']} {r['odds']} - Grade {r['grade']} ({r['score']})")

    # Grade distribution
    grades = {}
    for r in results:
        grades[r['grade']] = grades.get(r['grade'], 0) + 1

    print(f"\nGrade Distribution: {grades}")


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Main entry point - setup sheets and run screening."""
    print("="*70)
    print("UPSET TRACKER - SIMPLIFIED DAILY SCREENING")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("="*70)

    # Connect to spreadsheet
    print("\nConnecting to Google Sheets...")
    try:
        spreadsheet = get_spreadsheet()
        print(f"✓ Connected to: {spreadsheet.title}")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return

    # Setup sheets (simple 2-tab structure like stock tracker)
    print("\n" + "="*70)
    print("SETTING UP SIMPLIFIED SHEETS")
    print("="*70)

    picks_sheet = setup_daily_picks_sheet(spreadsheet)
    perf_sheet = setup_model_performance_sheet(spreadsheet)

    print("\n✓ Sheet structure:")
    print("  - Daily_Picks: Main picks with outcomes (18 columns)")
    print("  - Model_Performance: Auto-calculated analytics")

    # Run screening
    print("\n" + "="*70)
    print("RUNNING SCREENING")
    print("="*70)

    all_results = []

    # NBA
    nba_results = run_nba_screening()
    all_results.extend(nba_results)

    # NHL
    nhl_results = run_nhl_screening()
    all_results.extend(nhl_results)

    # Display summary
    display_summary(all_results)

    # Save full analysis to JSON for deep analysis
    print("\n" + "="*70)
    print("SAVING ANALYSIS DATA")
    print("="*70)

    if all_results:
        # Legacy JSON logging (analysis_logs/)
        json_path = save_analysis_to_json(all_results)

        # New comprehensive archive (picks_archive/)
        print("\n  Archiving to comprehensive pick archive...")
        archived_count = 0
        for result in all_results:
            try:
                archive_entry = create_pick_archive_entry(
                    result=result,
                    game_context=result.get('game_context', {}),
                    full_analysis=result.get('full_analysis', {})
                )
                filepath = archive_pick(archive_entry)
                archived_count += 1
            except Exception as e:
                print(f"    Warning: Failed to archive {result.get('game', 'unknown')}: {e}")

        print(f"  ✓ Archived {archived_count} picks to picks_archive/")

    # Log to sheet
    print("\n" + "="*70)
    print("LOGGING TO SPREADSHEET")
    print("="*70)

    added = log_picks_to_sheet(picks_sheet, all_results)

    print("\n" + "="*70)
    print("DONE!")
    print("="*70)
    print(f"\nSpreadsheet: https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}")
    print(f"\nTabs:")
    print(f"  - Daily_Picks: Today's picks logged")
    print(f"  - Model_Performance: Auto-calculating win rates")
    print(f"\nData Storage:")
    print(f"  - Analysis logs: {ANALYSIS_LOGS_DIR}/")
    print(f"  - Pick archive: {os.path.join(os.path.dirname(__file__), '..', 'picks_archive')}/")
    print(f"\nDeep Analysis: python upset_deep_analyzer.py --analysis all")


if __name__ == "__main__":
    main()
