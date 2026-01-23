#!/usr/bin/env python3
"""
Upset Deep Analyzer - Advanced pattern analysis for model optimization.

This script performs deep analysis on archived picks to identify:
1. Factor performance correlations with outcomes
2. Factor combinations that work best together
3. Situational pattern analysis (rest, travel, home/away)
4. Verdict accuracy calibration
5. Sport-specific patterns (NBA vs NHL differences)
6. Timing and scheduling impact

Usage:
    python upset_deep_analyzer.py --analysis factors     # Factor performance
    python upset_deep_analyzer.py --analysis combos     # Factor combinations
    python upset_deep_analyzer.py --analysis situations # Situational patterns
    python upset_deep_analyzer.py --analysis verdicts   # Verdict calibration
    python upset_deep_analyzer.py --analysis sports     # Sport-specific
    python upset_deep_analyzer.py --analysis all        # Run all analyses
    python upset_deep_analyzer.py --export              # Export recommendations
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import Dict, List, Tuple, Any
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from upset_archive import get_all_closed_picks, get_archive_stats


def analyze_factor_performance(min_samples: int = 3) -> Dict[str, Any]:
    """
    Analyze which positive factors correlate with wins vs losses.

    Returns factor performance statistics sorted by win rate.
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 5:
        return {
            'error': 'Need at least 5 closed picks for meaningful analysis',
            'current_count': len(closed_picks)
        }

    # Track factor appearances in wins vs losses
    factor_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total': 0})

    for pick in closed_picks:
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        # Get positive factors
        positive_factors = pick.get('factor_analysis', {}).get('all_positive_factors', [])

        for factor in positive_factors:
            # Normalize factor text (remove numeric values for grouping)
            factor_normalized = _normalize_factor(factor)
            factor_stats[factor_normalized][outcome_key] += 1
            factor_stats[factor_normalized]['total'] += 1

    # Calculate win rates and filter by sample size
    results = {}
    for factor, stats in factor_stats.items():
        if stats['total'] >= min_samples:
            win_rate = (stats['wins'] / stats['total']) * 100
            results[factor] = {
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total': stats['total'],
                'win_rate': round(win_rate, 1)
            }

    # Sort by win rate
    sorted_results = dict(sorted(results.items(), key=lambda x: x[1]['win_rate'], reverse=True))

    return {
        'total_picks': len(closed_picks),
        'factors_analyzed': len(sorted_results),
        'factor_performance': sorted_results
    }


def analyze_negative_factors(min_samples: int = 3) -> Dict[str, Any]:
    """
    Analyze which negative factors (red flags) correlate with losses.

    High loss rate = factor is a good predictor of failure.
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 5:
        return {'error': 'Need at least 5 closed picks'}

    factor_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total': 0})

    for pick in closed_picks:
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        negative_factors = pick.get('factor_analysis', {}).get('all_negative_factors', [])

        for factor in negative_factors:
            factor_normalized = _normalize_factor(factor)
            factor_stats[factor_normalized][outcome_key] += 1
            factor_stats[factor_normalized]['total'] += 1

    results = {}
    for factor, stats in factor_stats.items():
        if stats['total'] >= min_samples:
            loss_rate = (stats['losses'] / stats['total']) * 100
            results[factor] = {
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total': stats['total'],
                'loss_rate': round(loss_rate, 1)
            }

    # Sort by loss rate (highest = most predictive of loss)
    sorted_results = dict(sorted(results.items(), key=lambda x: x[1]['loss_rate'], reverse=True))

    return {
        'total_picks': len(closed_picks),
        'negative_factor_performance': sorted_results
    }


def analyze_factor_combinations(min_samples: int = 3) -> Dict[str, Any]:
    """
    Analyze which combinations of factors work best together.

    E.g., "Rest advantage + Hot underdog" → win rate when both present
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 10:
        return {'error': 'Need at least 10 closed picks for combination analysis'}

    # Define factor categories for combination analysis
    factor_categories = {
        'rest': ['b2b', 'rest', 'fatigue', 'back-to-back'],
        'form': ['hot', 'cold', 'streak', 'l10', 'winning', 'losing'],
        'home': ['home', 'road', 'away'],
        'value': ['value', 'odds', 'line', 'movement'],
        'matchup': ['ats', 'cover', 'spread', 'head-to-head']
    }

    combo_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total': 0})

    for pick in closed_picks:
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        positive_factors = pick.get('factor_analysis', {}).get('all_positive_factors', [])
        factors_lower = [f.lower() for f in positive_factors]

        # Identify which categories are present
        categories_present = set()
        for category, keywords in factor_categories.items():
            for factor in factors_lower:
                if any(kw in factor for kw in keywords):
                    categories_present.add(category)
                    break

        # Track all 2-category combinations
        categories_list = sorted(list(categories_present))
        for i in range(len(categories_list)):
            for j in range(i + 1, len(categories_list)):
                combo = f"{categories_list[i]} + {categories_list[j]}"
                combo_stats[combo][outcome_key] += 1
                combo_stats[combo]['total'] += 1

        # Also track single categories
        for cat in categories_present:
            combo_stats[f"[{cat}]"][outcome_key] += 1
            combo_stats[f"[{cat}]"]['total'] += 1

    results = {}
    for combo, stats in combo_stats.items():
        if stats['total'] >= min_samples:
            win_rate = (stats['wins'] / stats['total']) * 100
            results[combo] = {
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total': stats['total'],
                'win_rate': round(win_rate, 1)
            }

    sorted_results = dict(sorted(results.items(), key=lambda x: x[1]['win_rate'], reverse=True))

    return {
        'total_picks': len(closed_picks),
        'combination_performance': sorted_results
    }


def analyze_situational_patterns() -> Dict[str, Any]:
    """
    Analyze performance by situational factors:
    - Home vs Away underdogs
    - Rest advantage scenarios
    - Back-to-back situations
    - Travel/timezone impacts
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 5:
        return {'error': 'Need at least 5 closed picks'}

    patterns = {
        'underdog_home': {'wins': 0, 'losses': 0},
        'underdog_away': {'wins': 0, 'losses': 0},
        'rest_advantage': {'wins': 0, 'losses': 0},
        'rest_disadvantage': {'wins': 0, 'losses': 0},
        'rest_even': {'wins': 0, 'losses': 0},
        'dog_b2b': {'wins': 0, 'losses': 0},
        'fav_b2b': {'wins': 0, 'losses': 0},
        'both_rested': {'wins': 0, 'losses': 0}
    }

    for pick in closed_picks:
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        situational = pick.get('situational', {})

        # Home/Away
        if situational.get('is_underdog_home'):
            patterns['underdog_home'][outcome_key] += 1
        else:
            patterns['underdog_away'][outcome_key] += 1

        # Rest advantage
        rest_adv = situational.get('rest_advantage', 0)
        if rest_adv > 0:
            patterns['rest_advantage'][outcome_key] += 1
        elif rest_adv < 0:
            patterns['rest_disadvantage'][outcome_key] += 1
        else:
            patterns['rest_even'][outcome_key] += 1

        # B2B situations
        if situational.get('is_back_to_back_underdog'):
            patterns['dog_b2b'][outcome_key] += 1
        if situational.get('is_back_to_back_favorite'):
            patterns['fav_b2b'][outcome_key] += 1

        # Both rested (neither B2B)
        if not situational.get('is_back_to_back_underdog') and not situational.get('is_back_to_back_favorite'):
            dog_rest = situational.get('underdog_rest_days', 1)
            fav_rest = situational.get('favorite_rest_days', 1)
            if dog_rest >= 2 and fav_rest >= 2:
                patterns['both_rested'][outcome_key] += 1

    # Calculate win rates
    results = {}
    for pattern, stats in patterns.items():
        total = stats['wins'] + stats['losses']
        if total > 0:
            win_rate = (stats['wins'] / total) * 100
            results[pattern] = {
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total': total,
                'win_rate': round(win_rate, 1)
            }

    return {
        'total_picks': len(closed_picks),
        'situational_patterns': results
    }


def analyze_verdict_calibration() -> Dict[str, Any]:
    """
    Analyze how well our verdicts predict outcomes.

    Checks if STRONG_BET actually wins more than BET, etc.
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 5:
        return {'error': 'Need at least 5 closed picks'}

    verdict_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total': 0, 'avg_score': []})

    for pick in closed_picks:
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        verdict = pick.get('scores', {}).get('verdict', 'SKIP')
        score = pick.get('scores', {}).get('composite_score', 50)

        verdict_stats[verdict][outcome_key] += 1
        verdict_stats[verdict]['total'] += 1
        verdict_stats[verdict]['avg_score'].append(score)

    results = {}
    expected_order = ['STRONG_BET', 'BET', 'LEAN', 'SKIP']

    for verdict in expected_order:
        if verdict in verdict_stats:
            stats = verdict_stats[verdict]
            total = stats['total']
            if total > 0:
                win_rate = (stats['wins'] / total) * 100
                avg_score = sum(stats['avg_score']) / len(stats['avg_score'])
                results[verdict] = {
                    'wins': stats['wins'],
                    'losses': stats['losses'],
                    'total': total,
                    'win_rate': round(win_rate, 1),
                    'avg_score': round(avg_score, 1)
                }

    # Check calibration
    calibration_issues = []
    if 'STRONG_BET' in results and 'BET' in results:
        if results['STRONG_BET']['win_rate'] < results['BET']['win_rate']:
            calibration_issues.append("STRONG_BET winning less than BET - review thresholds")

    if 'LEAN' in results and 'SKIP' in results:
        if results['SKIP']['win_rate'] > results['LEAN']['win_rate']:
            calibration_issues.append("SKIP winning more than LEAN - thresholds may be too conservative")

    return {
        'total_picks': len(closed_picks),
        'verdict_performance': results,
        'calibration_issues': calibration_issues
    }


def analyze_by_sport() -> Dict[str, Any]:
    """
    Compare performance between NBA and NHL.

    Identifies which sport the model performs better on.
    """
    nba_picks = get_all_closed_picks(sport='NBA')
    nhl_picks = get_all_closed_picks(sport='NHL')

    results = {}

    for sport, picks in [('NBA', nba_picks), ('NHL', nhl_picks)]:
        if not picks:
            continue

        wins = sum(1 for p in picks if p.get('outcome', {}).get('result') == 'WON')
        losses = len(picks) - wins

        # Analyze by verdict for this sport
        verdict_breakdown = defaultdict(lambda: {'wins': 0, 'losses': 0})
        for pick in picks:
            verdict = pick.get('scores', {}).get('verdict', 'SKIP')
            is_win = pick.get('outcome', {}).get('result') == 'WON'
            verdict_breakdown[verdict]['wins' if is_win else 'losses'] += 1

        verdict_stats = {}
        for verdict, stats in verdict_breakdown.items():
            total = stats['wins'] + stats['losses']
            if total > 0:
                verdict_stats[verdict] = {
                    'wins': stats['wins'],
                    'losses': stats['losses'],
                    'win_rate': round((stats['wins'] / total) * 100, 1)
                }

        results[sport] = {
            'total_picks': len(picks),
            'wins': wins,
            'losses': losses,
            'win_rate': round((wins / len(picks)) * 100, 1) if picks else 0,
            'by_verdict': verdict_stats
        }

    return results


def analyze_score_ranges() -> Dict[str, Any]:
    """
    Analyze win rate by composite score ranges.

    Helps determine if score thresholds are properly calibrated.
    """
    closed_picks = get_all_closed_picks()

    if len(closed_picks) < 10:
        return {'error': 'Need at least 10 closed picks'}

    ranges = {
        '75+': {'wins': 0, 'losses': 0},
        '70-74': {'wins': 0, 'losses': 0},
        '65-69': {'wins': 0, 'losses': 0},
        '60-64': {'wins': 0, 'losses': 0},
        '55-59': {'wins': 0, 'losses': 0},
        '50-54': {'wins': 0, 'losses': 0},
        '<50': {'wins': 0, 'losses': 0}
    }

    for pick in closed_picks:
        score = pick.get('scores', {}).get('composite_score', 50)
        is_win = pick.get('outcome', {}).get('result') == 'WON'
        outcome_key = 'wins' if is_win else 'losses'

        if score >= 75:
            ranges['75+'][outcome_key] += 1
        elif score >= 70:
            ranges['70-74'][outcome_key] += 1
        elif score >= 65:
            ranges['65-69'][outcome_key] += 1
        elif score >= 60:
            ranges['60-64'][outcome_key] += 1
        elif score >= 55:
            ranges['55-59'][outcome_key] += 1
        elif score >= 50:
            ranges['50-54'][outcome_key] += 1
        else:
            ranges['<50'][outcome_key] += 1

    results = {}
    for range_name, stats in ranges.items():
        total = stats['wins'] + stats['losses']
        if total > 0:
            results[range_name] = {
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total': total,
                'win_rate': round((stats['wins'] / total) * 100, 1)
            }

    return {
        'total_picks': len(closed_picks),
        'score_range_performance': results
    }


def _normalize_factor(factor: str) -> str:
    """Normalize factor text for grouping similar factors."""
    import re

    # Remove specific numeric values but keep the structure
    factor = re.sub(r'\+\d+\.?\d*', '+X', factor)
    factor = re.sub(r'-\d+\.?\d*', '-X', factor)
    factor = re.sub(r'\d+-\d+', 'X-Y', factor)

    # Standardize common variations
    factor = factor.strip()

    return factor


def generate_recommendations() -> Dict[str, Any]:
    """
    Generate actionable recommendations based on all analyses.
    """
    recommendations = {
        'generated_at': datetime.now().isoformat(),
        'data_sufficiency': {},
        'factor_recommendations': [],
        'threshold_recommendations': [],
        'sport_recommendations': [],
        'proposed_weight_changes': []
    }

    # Check data sufficiency
    stats = get_archive_stats()
    recommendations['data_sufficiency'] = {
        'total_picks': stats['total_picks'],
        'closed_picks': stats['closed_picks'],
        'ready_for_optimization': stats['closed_picks'] >= 20,
        'minimum_needed': 20
    }

    if stats['closed_picks'] < 10:
        recommendations['note'] = 'Not enough data for reliable recommendations. Need at least 20 closed picks.'
        return recommendations

    # Factor recommendations
    factor_analysis = analyze_factor_performance()
    if 'factor_performance' in factor_analysis:
        for factor, stats in list(factor_analysis['factor_performance'].items())[:5]:
            if stats['win_rate'] >= 65 and stats['total'] >= 5:
                recommendations['factor_recommendations'].append({
                    'action': 'INCREASE_WEIGHT',
                    'factor': factor,
                    'win_rate': stats['win_rate'],
                    'sample_size': stats['total'],
                    'reason': f"Strong win rate ({stats['win_rate']}%) with adequate sample"
                })

        # Low performers
        for factor, stats in list(factor_analysis['factor_performance'].items())[-3:]:
            if stats['win_rate'] <= 35 and stats['total'] >= 5:
                recommendations['factor_recommendations'].append({
                    'action': 'DECREASE_WEIGHT',
                    'factor': factor,
                    'win_rate': stats['win_rate'],
                    'sample_size': stats['total'],
                    'reason': f"Poor win rate ({stats['win_rate']}%) suggests factor isn't predictive"
                })

    # Verdict calibration recommendations
    verdict_analysis = analyze_verdict_calibration()
    if verdict_analysis.get('calibration_issues'):
        for issue in verdict_analysis['calibration_issues']:
            recommendations['threshold_recommendations'].append({
                'action': 'REVIEW_THRESHOLDS',
                'issue': issue
            })

    # Sport-specific recommendations
    sport_analysis = analyze_by_sport()
    nba = sport_analysis.get('NBA', {})
    nhl = sport_analysis.get('NHL', {})

    if nba and nhl:
        nba_rate = nba.get('win_rate', 50)
        nhl_rate = nhl.get('win_rate', 50)

        if abs(nba_rate - nhl_rate) > 15:
            better_sport = 'NBA' if nba_rate > nhl_rate else 'NHL'
            worse_sport = 'NHL' if nba_rate > nhl_rate else 'NBA'
            recommendations['sport_recommendations'].append({
                'observation': f"{better_sport} performing significantly better ({max(nba_rate, nhl_rate):.1f}% vs {min(nba_rate, nhl_rate):.1f}%)",
                'recommendation': f"Review {worse_sport} model weights or consider sport-specific adjustments"
            })

    return recommendations


def print_analysis_report(analysis_type: str = 'all'):
    """Print formatted analysis report."""
    print("\n" + "=" * 70)
    print("UPSET TRACKER - DEEP ANALYSIS REPORT")
    print("=" * 70)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    stats = get_archive_stats()
    print(f"Archive Statistics:")
    print(f"  Total picks: {stats['total_picks']}")
    print(f"  Closed picks: {stats['closed_picks']}")
    print(f"  Open picks: {stats['open_picks']}")
    if stats['closed_picks'] > 0:
        print(f"  Overall win rate: {stats['win_rate']}%")

    if stats['closed_picks'] < 5:
        print("\n⚠️  Need at least 5 closed picks for meaningful analysis")
        print(f"   Current: {stats['closed_picks']} picks")
        return

    if analysis_type in ['factors', 'all']:
        print("\n" + "-" * 70)
        print("[1] POSITIVE FACTOR PERFORMANCE")
        print("-" * 70)
        factor_analysis = analyze_factor_performance()
        if 'factor_performance' in factor_analysis:
            print(f"\n{'Factor':<45} {'Win Rate':<12} {'Sample':<10}")
            print("-" * 70)
            for factor, stats in list(factor_analysis['factor_performance'].items())[:15]:
                status = "✓" if stats['win_rate'] >= 60 else "✗" if stats['win_rate'] < 40 else " "
                print(f"{status} {factor[:43]:<43} {stats['win_rate']:>6.1f}%      {stats['total']:<10}")

        print("\n" + "-" * 70)
        print("[2] NEGATIVE FACTOR ANALYSIS (Red Flags)")
        print("-" * 70)
        neg_analysis = analyze_negative_factors()
        if 'negative_factor_performance' in neg_analysis:
            print(f"\n{'Factor':<45} {'Loss Rate':<12} {'Sample':<10}")
            print("-" * 70)
            for factor, stats in list(neg_analysis['negative_factor_performance'].items())[:10]:
                print(f"  {factor[:43]:<43} {stats['loss_rate']:>6.1f}%      {stats['total']:<10}")

    if analysis_type in ['combos', 'all']:
        print("\n" + "-" * 70)
        print("[3] FACTOR COMBINATION PERFORMANCE")
        print("-" * 70)
        combo_analysis = analyze_factor_combinations()
        if 'combination_performance' in combo_analysis:
            print(f"\n{'Combination':<35} {'Win Rate':<12} {'Sample':<10}")
            print("-" * 70)
            for combo, stats in list(combo_analysis['combination_performance'].items())[:10]:
                print(f"  {combo:<33} {stats['win_rate']:>6.1f}%      {stats['total']:<10}")

    if analysis_type in ['situations', 'all']:
        print("\n" + "-" * 70)
        print("[4] SITUATIONAL PATTERNS")
        print("-" * 70)
        sit_analysis = analyze_situational_patterns()
        if 'situational_patterns' in sit_analysis:
            print(f"\n{'Situation':<25} {'Win Rate':<12} {'Record':<15}")
            print("-" * 70)
            for pattern, stats in sit_analysis['situational_patterns'].items():
                record = f"{stats['wins']}-{stats['losses']}"
                print(f"  {pattern:<23} {stats['win_rate']:>6.1f}%      {record:<15}")

    if analysis_type in ['verdicts', 'all']:
        print("\n" + "-" * 70)
        print("[5] VERDICT CALIBRATION")
        print("-" * 70)
        verdict_analysis = analyze_verdict_calibration()
        if 'verdict_performance' in verdict_analysis:
            print(f"\n{'Verdict':<15} {'Win Rate':<12} {'Record':<12} {'Avg Score':<10}")
            print("-" * 70)
            for verdict in ['STRONG_BET', 'BET', 'LEAN', 'SKIP']:
                if verdict in verdict_analysis['verdict_performance']:
                    stats = verdict_analysis['verdict_performance'][verdict]
                    record = f"{stats['wins']}-{stats['losses']}"
                    print(f"  {verdict:<13} {stats['win_rate']:>6.1f}%      {record:<12} {stats['avg_score']:<10}")

            if verdict_analysis.get('calibration_issues'):
                print("\n⚠️  Calibration Issues:")
                for issue in verdict_analysis['calibration_issues']:
                    print(f"   - {issue}")

    if analysis_type in ['sports', 'all']:
        print("\n" + "-" * 70)
        print("[6] PERFORMANCE BY SPORT")
        print("-" * 70)
        sport_analysis = analyze_by_sport()
        print(f"\n{'Sport':<8} {'Win Rate':<12} {'Record':<12}")
        print("-" * 70)
        for sport, stats in sport_analysis.items():
            record = f"{stats['wins']}-{stats['losses']}"
            print(f"  {sport:<6} {stats['win_rate']:>6.1f}%      {record:<12}")

    if analysis_type in ['scores', 'all']:
        print("\n" + "-" * 70)
        print("[7] PERFORMANCE BY SCORE RANGE")
        print("-" * 70)
        score_analysis = analyze_score_ranges()
        if 'score_range_performance' in score_analysis:
            print(f"\n{'Score Range':<12} {'Win Rate':<12} {'Record':<12}")
            print("-" * 70)
            for range_name in ['75+', '70-74', '65-69', '60-64', '55-59', '50-54', '<50']:
                if range_name in score_analysis['score_range_performance']:
                    stats = score_analysis['score_range_performance'][range_name]
                    record = f"{stats['wins']}-{stats['losses']}"
                    print(f"  {range_name:<10} {stats['win_rate']:>6.1f}%      {record:<12}")

    print("\n" + "=" * 70)
    print("END OF ANALYSIS")
    print("=" * 70 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Deep analysis of upset tracker picks")
    parser.add_argument(
        '--analysis',
        choices=['factors', 'combos', 'situations', 'verdicts', 'sports', 'scores', 'all'],
        default='all',
        help='Type of analysis to run'
    )
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export recommendations to JSON file'
    )

    args = parser.parse_args()

    # Print analysis report
    print_analysis_report(args.analysis)

    # Export recommendations if requested
    if args.export:
        recommendations = generate_recommendations()
        output_file = f"upset_recommendations_{datetime.now().strftime('%Y%m%d')}.json"
        output_path = os.path.join(os.path.dirname(__file__), '..', output_file)
        with open(output_path, 'w') as f:
            json.dump(recommendations, f, indent=2)
        print(f"\n✓ Recommendations exported to: {output_file}\n")


if __name__ == "__main__":
    main()
