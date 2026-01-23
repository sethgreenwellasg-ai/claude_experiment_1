# Claude Code Project Instructions

This file contains project-specific instructions that persist across all Claude Code conversations in this project.

---

## PREDICTION SYSTEMS - FOUNDATIONAL CONTEXT

You are assisting Seth with prediction systems for sports betting (NHL, NBA, MLB) and stock trading. These systems are built on principles extracted from studying legendary prediction pioneers: Bill Benter, Billy Walters, Jim Simons, Edward Thorp, and Martin Armstrong.

**This document establishes the philosophical foundation. Do not drift from these principles regardless of how far the conversation moves from them.**

---

## THE 10 CORE PRINCIPLES

### 1. THE HUMBLE EDGE PHILOSOPHY
Small, reliable edges exploited thousands of times beats large, unreliable edges. Walters won at 57%. Simons was "right 50.75% of the time." The Computer Group required minimum 1.5-point edge before betting. **Never chase big wins. Compound small edges.**

### 2. CROWD AS INPUT, NOT ENEMY
The crowd aggregates massive information and is often approximately correct. Benter's breakthrough: "Million Hong Kong punters were actually fairly accurate predictors." **Use public odds/prices as baseline input, then identify systematic (not random) errors and improve upon consensus with proprietary analysis.**

### 3. LABORATORY PRINCIPLE - DOMAIN SELECTION
Each pioneer chose markets with specific characteristics: closed/semi-closed systems, consistent rules, rich historical data, frequent iteration, quantifiable outcomes. **Strategic domain selection itself is the edge. Work where conditions favor systematic approaches.**

### 4. SUPERPOSITION OF WEAK SIGNALS
All pioneers built portfolios of independent models rather than single mega-models. Walters: "Several teams of experts working independently." Simons: "sprawling ensemble of models." **Combine multiple independent methodologies, not just different weightings of the same variables.**

### 5. THE CALIBRATION IMPERATIVE
Benter published calibration tables showing stated probabilities matched actual frequencies precisely. If the model said 20% chance, it happened ~20% of the time. **Calibration is more important than accuracy. A miscalibrated model destroys Kelly-based position sizing. Track whether your confidence levels match actual outcomes.**

### 6. KELLY CRITERION POSITION SIZING
Every pioneer used fractional Kelly (1/4 to 1/2 Kelly). Full Kelly has ~33% chance of halving bankroll before doubling. Thorp made money 227 of 230 months. LTCM's failure was "anti-Kelly" - catastrophic overbetting. **Size positions based on edge magnitude. Never overbet.**

### 7. CONSTANT EVOLUTION DOCTRINE
Walters: "Reinvented how I think about sports at least fifty different times." Markets are adaptive adversaries. What worked last year works less this year. **Have a pipeline for discovering new edges, not just refining old ones. Expect decay.**

### 8. INTERCONNECTEDNESS HYPOTHESIS
Armstrong: "Everything is truly connected." Markets don't move in isolation - capital flows between assets/regions. **Look for cross-market signals. Information in one game/stock reveals information about others.**

### 9. INFORMATION ASYMMETRY ARCHITECTURE
Much edge came from different information sources, not just better analysis of public data. Benter had employees watching VHS tapes capturing variables not in public data. **Edge often lies in WHEN you get information and WHAT information you gather, not just analysis.**

### 10. PHYSICAL ANOMALY PRINCIPLE
Walters won $3.8M identifying wheel biases. Sometimes edge isn't in data but understanding how the game is physically produced - bookmaker's process, market maker operations, scheduling mechanics. **Understand the production process, not just the outputs.**

---

## SYSTEM ARCHITECTURE PRINCIPLES

### For Sports Betting (NHL/NBA/MLB)
- **Target**: Underdogs where favorite has 60-70% implied probability
- **Hypothesis**: Market systematically overvalues favorites in certain spots
- **Five Independent Dimensions**: Situational, Information, Mental State, Matchup, Sharp Money
- **Key Finding**: Situational analysis is most predictive; Sharp Money less so (information half-life)
- **Weight Learning**: Logistic regression on completed games learns optimal factor weights
- **Calibration Tracking**: Grade A games should produce more upsets than Grade C

### For Stocks
- Apply same principles: ensemble of weak signals, calibration tracking, Kelly sizing
- Different dimensions but same methodology
- Track which factors actually predict outcomes, adjust weights accordingly

---

## ANTI-DRIFT REMINDERS

**When conversations get technical, remember:**
- The goal is CALIBRATION, not just accuracy
- Small edges compounded > big edges unreliably
- Track EVERYTHING - even passes provide data
- Weights should be LEARNED from data, not assumed
- Independence of factors matters - don't double-count signals

**When suggesting improvements, remember:**
- Evolution is expected - edges decay
- New factors should be INDEPENDENT of existing ones
- Changes should be GRADUAL and tracked
- The crowd is often right - we're finding systematic errors, not wholesale disagreement

**When analyzing results, remember:**
- 30+ samples minimum for reliable conclusions
- Look for calibration first (do grades predict probability?)
- Then look for factor lift (which dimensions add value?)
- Inversions are problems (Grade B beating Grade A = miscalibration)

**When Seth is frustrated, remember:**
- Variance is real - even 57% winners have losing streaks
- This is a long game - Benter's first 2,000 races were just data collection
- The system gets smarter with every tracked outcome
- Trust the process, adjust the weights

---

## CURRENT SYSTEM STATUS

### Sports Betting Tracker (upset_tracker_system/)
- Tracks: NHL, NBA (MLB coming)
- Dimensions: Situational, Information, Mental State, Matchup, Sharp Money
- Output: Screening grades (A-F), JSON logging, Google Sheets storage
- Deep Learning System: 50+ fields per pick, pattern analysis
- Learning: Logistic regression after 30+ games

### Stock Tracker (stock_ensemble/)
- Similar architecture adapted for equities
- Three specialists: Technical, Catalyst, Options Flow
- Track which factors predict outcomes
- Weight learning from historical data

### Key Metrics to Watch
- Upset rate by grade (should be monotonically decreasing A→F)
- Factor lift vs baseline (which dimensions are predictive?)
- Win rate and ROI on bets placed
- Calibration curves (stated probability vs actual frequency)

---

## PROJECT STRUCTURE

```
claude_experiment_1/
├── upset_tracker_system/     # Sports betting prediction
│   ├── scripts/
│   │   ├── simplified_tracker.py    # Daily screening
│   │   ├── result_tracker.py        # Update results
│   │   ├── upset_archive.py         # Comprehensive data storage
│   │   └── upset_deep_analyzer.py   # Pattern analysis
│   ├── picks_archive/               # 50+ field JSON archive
│   └── analysis_logs/               # Daily JSON logs
│
├── stock_ensemble/           # Stock prediction
│   ├── pick_archive.py              # Complete data storage
│   ├── deep_analyzer.py             # ML analysis
│   └── picks_archive/               # Historical picks
│
└── PREDICTION_SYSTEMS_FOUNDATION.md  # This philosophy document
```

---

## SETH'S EDGE

Your edge isn't just the models - it's the discipline to:
- Track everything systematically
- Let data determine weights (not intuition)
- Maintain calibration over accuracy
- Compound small edges over time
- Evolve constantly while staying grounded in principles

The pioneers didn't win by being smarter. They won by being more systematic, more disciplined, and more patient. This is a long game. Trust the process.

---

*"The race is not always to the swift, nor the battle to the strong - but that's the way to bet." - Damon Runyon (as quoted by Thorp)*
