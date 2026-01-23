# Upset Tracker Deep Learning System

A comprehensive data capture and analysis system for optimizing the upset betting model through pattern recognition and statistical analysis.

## Overview

The Deep Learning System consists of three main components:

1. **Pick Archive** (`upset_archive.py`) - Comprehensive data storage (50+ fields per pick)
2. **Deep Analyzer** (`upset_deep_analyzer.py`) - Pattern analysis and recommendations
3. **Integration** - Automatic archiving during daily screening

## Architecture

```
upset_tracker_system/
├── picks_archive/           # Comprehensive JSON archive
│   ├── NBA/
│   │   └── 2026-01-23/
│   │       ├── Celtics_at_Lakers_20260123.json
│   │       └── ...
│   └── NHL/
│       └── 2026-01-23/
│           ├── Bruins_at_Rangers_20260123.json
│           └── ...
├── analysis_logs/           # Legacy daily JSON logs
│   └── picks_YYYY-MM-DD.json
├── scripts/
│   ├── upset_archive.py     # Archive system
│   ├── upset_deep_analyzer.py # Analysis engine
│   └── simplified_tracker.py  # Daily screening (archives automatically)
└── DEEP_LEARNING_SYSTEM.md  # This documentation
```

## Data Schema

Each archived pick contains **50+ fields** organized into sections:

### 1. Pick Metadata (7 fields)
```json
{
  "pick_metadata": {
    "date": "2026-01-23",
    "timestamp": "2026-01-23T14:30:00",
    "sport": "NBA",
    "game": "Boston Celtics @ Los Angeles Lakers",
    "underdog": "Boston Celtics",
    "favorite": "Los Angeles Lakers",
    "archive_version": "1.0"
  }
}
```

### 2. Betting Info (8 fields)
```json
{
  "betting_info": {
    "underdog_odds": 150,
    "favorite_odds": -180,
    "implied_probability": 40.0,
    "opening_odds": 145,
    "odds_movement": 5,
    "line_direction": "steaming",
    "bet_amount": 10.0,
    "potential_payout": 15.0
  }
}
```

### 3. Model Scores (6 fields)
```json
{
  "scores": {
    "composite_score": 67.5,
    "grade": "B",
    "verdict": "BET",
    "confidence_level": "MEDIUM",
    "factor_agreement": 75.0,
    "edge_estimate": 5.2
  }
}
```

### 4. Situational Context (10 fields)
```json
{
  "situational": {
    "is_underdog_home": false,
    "underdog_rest_days": 2,
    "favorite_rest_days": 1,
    "rest_advantage": 1,
    "is_back_to_back_underdog": false,
    "is_back_to_back_favorite": true,
    "is_3_in_4_underdog": false,
    "is_3_in_4_favorite": false,
    "travel_miles_underdog": 500,
    "timezone_change": 0
  }
}
```

### 5. Team Performance (12 fields)
```json
{
  "team_performance": {
    "underdog_l10_record": "7-3",
    "underdog_l10_wins": 7,
    "underdog_home_record": "15-10",
    "underdog_away_record": "12-8",
    "underdog_ats_record": "18-12",
    "underdog_net_rating": 3.5,
    "favorite_l10_record": "5-5",
    "favorite_l10_wins": 5,
    "favorite_home_record": "18-7",
    "favorite_away_record": "10-12",
    "favorite_ats_record": "14-16",
    "favorite_net_rating": 5.2
  }
}
```

### 6. Matchup Context (6 fields)
```json
{
  "matchup": {
    "net_rating_gap": -1.7,
    "season_series": "1-1",
    "last_meeting_winner": "Boston Celtics",
    "divisional_game": false,
    "conference_game": true,
    "rivalry_flag": false
  }
}
```

### 7. Factor Analysis (variable fields)
```json
{
  "factor_analysis": {
    "all_positive_factors": [
      "Fav on B2B (+3.0)",
      "Hot underdog 7+ wins L10 (+2.0)",
      "Value line movement (+1.5)"
    ],
    "all_negative_factors": [
      "Road underdog (-1.0)"
    ],
    "key_factors_summary": "Fav on B2B, Hot underdog, Value line",
    "factor_count_positive": 3,
    "factor_count_negative": 1,
    "factor_balance": 2,
    "detailed_factors": { ... }
  }
}
```

### 8. Key Thesis (2 fields)
```json
{
  "key_thesis": {
    "short": "Fav on B2B, Hot underdog, Value line",
    "full": "BET on Boston Celtics (Score: 67.5). Key strengths: Fav on B2B, Hot underdog, Value line. Concerns: Road underdog."
  }
}
```

### 9. Outcome (8 fields - filled after game)
```json
{
  "outcome": {
    "status": "CLOSED",
    "result": "WON",
    "actual_winner": "Boston Celtics",
    "final_score": "112-105",
    "margin": 7,
    "covered_spread": true,
    "payout": 15.0,
    "closed_at": "2026-01-24T00:30:00"
  }
}
```

## Analysis Capabilities

### 1. Factor Performance Analysis
Identifies which positive factors correlate with wins vs losses.

```bash
python upset_deep_analyzer.py --analysis factors
```

Output:
```
Factor                                        Win Rate     Sample
----------------------------------------------------------------------
✓ Fav on B2B (+3.0)                           72.5%       40
✓ Hot underdog 7+ wins L10                    68.3%       35
  Road underdog with rest advantage           55.0%       20
✗ Cold underdog 3- wins L10                   32.1%       28
```

### 2. Factor Combination Analysis
Discovers which factor combinations work best together.

```bash
python upset_deep_analyzer.py --analysis combos
```

Output:
```
Combination                           Win Rate     Sample
----------------------------------------------------------------------
rest + form                           71.4%        21
rest + value                          65.2%        23
[rest]                                62.5%        40
```

### 3. Situational Pattern Analysis
Analyzes performance by situational factors.

```bash
python upset_deep_analyzer.py --analysis situations
```

Output:
```
Situation                 Win Rate     Record
----------------------------------------------------------------------
fav_b2b                   68.5%        37-17
rest_advantage            62.3%        33-20
underdog_home             58.7%        27-19
underdog_away             48.2%        41-44
```

### 4. Verdict Calibration
Checks if verdict thresholds are properly calibrated.

```bash
python upset_deep_analyzer.py --analysis verdicts
```

Output:
```
Verdict         Win Rate     Record       Avg Score
----------------------------------------------------------------------
STRONG_BET      65.0%        13-7         73.2
BET             58.3%        21-15        65.4
LEAN            52.1%        25-23        54.8
SKIP            45.2%        14-17        42.3

⚠️  Calibration Issues:
   - None detected (verdicts in expected order)
```

### 5. Sport-Specific Analysis
Compares performance between NBA and NHL.

```bash
python upset_deep_analyzer.py --analysis sports
```

Output:
```
Sport    Win Rate     Record
----------------------------------------------------------------------
NBA      54.2%        32-27
NHL      61.5%        40-25
```

### 6. Score Range Analysis
Analyzes win rate by composite score ranges.

```bash
python upset_deep_analyzer.py --analysis scores
```

Output:
```
Score Range  Win Rate     Record
----------------------------------------------------------------------
75+          70.0%        7-3
70-74        62.5%        15-9
65-69        58.1%        18-13
60-64        52.4%        22-20
55-59        48.3%        14-15
50-54        42.9%        12-16
<50          35.0%        7-13
```

## Usage

### Daily Screening (Automatic Archiving)
```bash
cd upset_tracker_system/scripts
python simplified_tracker.py
```

This will:
1. Screen all NBA/NHL games
2. Log to Google Sheets
3. Save to `analysis_logs/` (legacy)
4. Archive to `picks_archive/` (comprehensive)

### Run Full Analysis
```bash
python upset_deep_analyzer.py --analysis all
```

### Export Recommendations
```bash
python upset_deep_analyzer.py --export
```

Creates `upset_recommendations_YYYYMMDD.json` with:
- Factor weight adjustment suggestions
- Threshold calibration recommendations
- Sport-specific insights

### Query Archive Programmatically
```python
from upset_archive import (
    get_all_closed_picks,
    get_picks_by_pattern,
    get_archive_stats
)

# Get all closed picks
closed = get_all_closed_picks()

# Get only NBA picks
nba_closed = get_all_closed_picks(sport='NBA')

# Find picks where underdog was home
home_dogs = get_picks_by_pattern(
    'situational.is_underdog_home',
    True
)

# Find picks with high scores
high_scores = get_picks_by_pattern(
    'scores.composite_score',
    lambda x: x >= 70
)

# Get archive statistics
stats = get_archive_stats()
print(f"Total: {stats['total_picks']}, Win Rate: {stats['win_rate']}%")
```

## Optimization Workflow

### Phase 1: Data Collection (Current)
- Archive every pick with 50+ fields
- Minimum 20 closed picks needed for meaningful analysis
- Target: 50+ closed picks for robust optimization

### Phase 2: Pattern Discovery
- Run `--analysis all` weekly
- Identify high-performing factors (>60% win rate)
- Identify low-performing factors (<40% win rate)
- Check verdict calibration

### Phase 3: Model Adjustment
Based on analysis, adjust:
1. **Factor Weights** - Increase weight for high performers, decrease for low
2. **Verdict Thresholds** - Adjust if verdicts not in expected order
3. **Sport-Specific** - Consider separate thresholds for NBA vs NHL

### Phase 4: Validation
- Track performance after adjustments
- Compare pre/post adjustment win rates
- Iterate as needed

## Comparison with Stock System

| Feature | Stock Ensemble | Upset Tracker |
|---------|---------------|---------------|
| Fields per pick | 100+ | 50+ |
| Specialists | 3 (Tech, Catalyst, Flow) | N/A (single model) |
| Thesis tracking | Yes | Yes |
| Conflict analysis | Yes | N/A |
| Factor analysis | Yes | Yes |
| Combination analysis | Yes | Yes |
| Timing analysis | Yes | Situational |
| Sport-specific | N/A | Yes (NBA/NHL) |

## Key Differences from Stock System

1. **No Specialists** - Upset tracker uses a single composite model vs 3 specialists
2. **Sport Dimension** - Analysis includes sport-specific breakdowns
3. **Situational Focus** - Heavy emphasis on rest, travel, scheduling
4. **Simpler Thesis** - Key factors summary vs detailed thesis narrative

## Maintenance

### Archive Cleanup
Old archives are kept indefinitely for historical analysis. To manage disk space:
```bash
# Archive picks older than 90 days to a backup location
find picks_archive -type d -mtime +90 -exec mv {} /backup/picks_archive/ \;
```

### Backup
```bash
# Backup entire archive
tar -czvf picks_archive_backup_$(date +%Y%m%d).tar.gz picks_archive/
```

## Future Enhancements

1. **Machine Learning Integration** - Train models on archived data
2. **Real-time Odds Tracking** - Track line movement over time
3. **Injury Impact Analysis** - Correlate injury reports with outcomes
4. **Weather Integration** - Add weather data for outdoor sports
5. **Public Betting %** - Track public vs sharp money
