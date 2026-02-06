# 🚀 GETTING STARTED GUIDE

## Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run Quick Start Script
```bash
python quick_start.py
```

### Step 3: Choose Your Path
- **Beginner**: Select option 1 (Quick Scan) to try it out with sample data
- **Advanced**: Get an API key from https://the-odds-api.com and configure


## What's Included

### 📁 Core Files

1. **sports_arbitrage_finder.py** (Main Application)
   - Complete arbitrage detection system
   - Multi-market support (moneyline, spreads, totals)
   - Live monitoring capabilities
   - Database tracking
   - Notification system (email, Telegram, webhook)
   - Risk scoring
   - Bankroll management

2. **betting_calculator.py** (Advanced Calculators)
   - Kelly Criterion calculator
   - Value betting analyzer
   - Hedging calculator
   - Free bet converter
   - Dutching calculator
   - Bankroll simulators
   - Strategy comparison

3. **web_dashboard.py** (Web Interface)
   - Real-time monitoring dashboard
   - WebSocket updates
   - Statistics visualization
   - Mobile-responsive interface
   - Control panel for starting/stopping monitoring

4. **quick_start.py** (Easy Setup)
   - Interactive setup wizard
   - Guided configuration
   - Simple menu interface
   - No coding required

5. **examples.py** (Learning Tool)
   - 8 detailed examples
   - Step-by-step demonstrations
   - Copy-paste ready code
   - Educational comments

### 📄 Documentation

- **README.md**: Complete documentation with all features explained
- **GETTING_STARTED.md**: This file - quick start guide
- **config.json**: Configuration template with all options

### 🔧 Configuration

- **requirements.txt**: All Python dependencies
- **config.json**: Full configuration template


## File Sizes & Purpose

| File | Size | Purpose |
|------|------|---------|
| sports_arbitrage_finder.py | ~900 lines | Main application - production ready |
| betting_calculator.py | ~600 lines | Advanced betting calculations |
| web_dashboard.py | ~400 lines | Web-based monitoring interface |
| quick_start.py | ~300 lines | Beginner-friendly launcher |
| examples.py | ~400 lines | Educational examples |
| README.md | ~600 lines | Full documentation |


## Usage Scenarios

### Scenario 1: "I just want to try it"
```bash
python quick_start.py
# Select option 1 - Quick Scan
# Uses sample data, no setup needed
```

### Scenario 2: "I want to find real arbitrage"
```bash
python quick_start.py
# Select option 4 - Setup Wizard
# Enter your API key from The Odds API
# Configure your bankroll
# Select option 1 - Quick Scan
```

### Scenario 3: "I want continuous monitoring"
```bash
python quick_start.py
# Complete setup
# Select option 2 - Start Live Monitoring
# Set interval (60 seconds recommended)
# Notifications will alert you to opportunities
```

### Scenario 4: "I want the web dashboard"
```bash
python web_dashboard.py
# Open browser to http://localhost:5000
# Click "Start Monitoring" button
# View opportunities in real-time
```

### Scenario 5: "I want to learn the math"
```bash
python betting_calculator.py
# See demonstrations of:
# - Kelly Criterion
# - Value betting
# - Hedging strategies
# - Free bet conversion
# - Bankroll simulations
```

### Scenario 6: "I want to see code examples"
```bash
python examples.py
# Interactive menu with 8 examples
# Each shows different feature
# Can run individually or all at once
```


## Installation Guide (Detailed)

### Windows
```bash
# 1. Install Python 3.8+ from python.org

# 2. Open Command Prompt and navigate to folder
cd C:\path\to\arbitrage-finder

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run quick start
python quick_start.py
```

### Mac/Linux
```bash
# 1. Python usually pre-installed, or use homebrew:
# brew install python3

# 2. Navigate to folder
cd ~/path/to/arbitrage-finder

# 3. Install dependencies
pip3 install -r requirements.txt

# 4. Run quick start
python3 quick_start.py
```

### Using Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python quick_start.py
```


## Getting an API Key

### The Odds API (Recommended - Free Tier)

1. Visit: https://the-odds-api.com
2. Click "Get Started" or "Sign Up"
3. Create account (email verification required)
4. Go to dashboard
5. Copy your API key
6. Free tier includes:
   - 500 requests per month
   - Access to 40+ sports
   - Real-time odds
   - Multiple bookmakers

### Alternative: Use Sample Data
- No API key needed
- Good for learning and testing
- Limited to pre-defined sample events
- Select this option in quick_start.py


## Configuration Options

### Minimal Configuration (Just to Start)
```python
config = {
    'bankroll': {
        'total_bankroll': 1000.0,
        'max_stake_percentage': 5.0
    }
}
```

### Recommended Configuration
```python
config = {
    'notifications': {
        'enabled': ['console'],  # Add 'telegram' when ready
    },
    'bankroll': {
        'total_bankroll': 10000.0,
        'max_stake_percentage': 5.0,
        'min_profit_threshold': 0.5,
        'kelly_criterion': False,
        'conservative_kelly': 0.25
    }
}
```

### Full Configuration
See `config.json` for all available options including:
- Email notifications
- Telegram alerts
- Webhook integrations
- Risk management
- Sport/market filters
- Database settings


## First Time Workflow

### 1. Installation (5 minutes)
```bash
pip install -r requirements.txt
```

### 2. Quick Test (2 minutes)
```bash
python quick_start.py
# Select option 1
# View sample arbitrage opportunity
```

### 3. Get API Key (10 minutes)
- Sign up at the-odds-api.com
- Verify email
- Copy API key

### 4. Configure (5 minutes)
```bash
python quick_start.py
# Select option 4 (Setup Wizard)
# Enter API key
# Set bankroll
# Configure notifications
```

### 5. First Real Scan (2 minutes)
```bash
# Select option 1 (Quick Scan)
# Wait for results
# Review opportunities
```

### 6. Start Monitoring (Ongoing)
```bash
# Select option 2 (Live Monitoring)
# Set interval (60-120 seconds)
# Keep terminal open
# Receive alerts when found
```


## Troubleshooting

### "Module not found" errors
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

### "No API key provided"
```bash
# Solution 1: Use sample data (good for testing)
# Just press Enter when asked for API key

# Solution 2: Get free API key
# Visit the-odds-api.com and sign up
```

### "No opportunities found"
```bash
# This is normal! Arbitrage is rare. Try:
# 1. Lower min_profit_threshold to 0.3%
# 2. Scan multiple times
# 3. Check different sports
# 4. Monitor continuously
```

### Telegram not working
```bash
# Checklist:
# 1. Created bot via @BotFather?
# 2. Got bot token?
# 3. Got your chat ID from @userinfobot?
# 4. Started a chat with your bot?
# 5. Correct credentials in config?
```

### Database errors
```bash
# Solution: Delete and recreate
rm arbitrage_history.db
python quick_start.py
# Database will be recreated automatically
```


## Understanding Your First Results

When you see an arbitrage opportunity, here's what it means:

```
Event: Lakers vs Warriors
Profit: 1.2%
Risk Score: 3.5/10

Bet 1: Lakers @ 2.15 on DraftKings (48.5% of stake)
Bet 2: Warriors @ 1.95 on FanDuel (51.5% of stake)

Total Stake: $500
Guaranteed Profit: $6.00
```

**Interpretation:**
- You need accounts at both DraftKings and FanDuel
- Bet $242.50 on Lakers at DraftKings
- Bet $257.50 on Warriors at FanDuel
- No matter who wins, you profit $6
- That's a 1.2% return in a few hours
- Risk score of 3.5 is low (good!)


## Next Steps

### After Your First Scan
1. ✅ Review the opportunities found
2. ✅ Check if you have accounts at the bookmakers
3. ✅ Verify the odds are still available
4. ✅ Calculate exact stakes using the calculator
5. ✅ Place bets quickly (odds change fast)

### Building Your System
1. Set up accounts at major bookmakers
2. Verify and fund accounts
3. Configure notifications
4. Start with live monitoring
5. Track your results
6. Adjust settings based on results

### Learning More
1. Read the full README.md
2. Run the examples.py file
3. Try the betting calculators
4. Experiment with different settings
5. Join betting forums to learn strategies


## Common Questions

**Q: How often should I scan?**
A: For live monitoring, 60-120 seconds is good. More frequent = more API calls.

**Q: What's a good minimum profit threshold?**
A: Start with 0.5%. Lower = more opportunities but tighter margins.

**Q: How much should I stake per opportunity?**
A: 2-5% of bankroll is conservative. Never risk money you can't afford to lose.

**Q: Are arbitrage opportunities common?**
A: No, they're rare. You might find 0-5 per day depending on sports coverage.

**Q: Is this legal?**
A: Sports betting laws vary by location. Arbitrage betting is generally legal where sports betting is legal, but check your local laws.

**Q: Will bookmakers ban me?**
A: Bookmakers don't like consistent winners. Use VPNs, vary bet sizes, and don't exclusively arbitrage.

**Q: Can I automate bet placement?**
A: This code finds opportunities but doesn't place bets. Automated betting requires integration with bookmaker APIs (usually not available to public).


## Support

- Check README.md for full documentation
- Review examples.py for code samples
- Test with sample data before using real money
- Start small and scale up
- Join betting communities for tips


## Safety Reminders

⚠️ **Important Disclaimers:**
- This is educational software
- No guarantees of profit
- Odds change rapidly
- Bets can be cancelled
- Only bet what you can afford to lose
- Check local gambling laws
- Bookmakers may limit accounts
- Always verify odds before betting
- Past performance doesn't guarantee future results


## Success Tips

✅ **For Best Results:**
1. Have funded accounts at 5+ bookmakers
2. Monitor during peak betting times
3. Act quickly when opportunities appear
4. Double-check all calculations
5. Keep detailed records
6. Start with small stakes
7. Use fractional Kelly (1/4 or 1/2)
8. Diversify across sports
9. Be patient - good opportunities are rare
10. Learn from each arbitrage


---

**Ready to start? Run:**
```bash
python quick_start.py
```

Good luck! 🍀
