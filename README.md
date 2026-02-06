# Advanced Sports Betting Arbitrage Finder

A comprehensive Python-based system for finding and analyzing sports betting arbitrage opportunities across multiple bookmakers and markets.

## 🎯 Features

### Core Arbitrage Detection
- **Multi-Market Support**: Moneyline (H2H), Spreads, Totals, Alternate Lines
- **Real-time Monitoring**: Continuous scanning with configurable intervals
- **Smart Caching**: Reduces API calls while maintaining data freshness
- **Risk Scoring**: Automated risk assessment (0-10 scale) for each opportunity

### Advanced Analysis
- **Spread Discrepancy Detection**: Find favorable spreads across bookmakers
- **Middle Betting Opportunities**: Identify scenarios where both bets can win
- **Value Bet Analysis**: Calculate Expected Value (EV) for all bets
- **Implied Probability Comparison**: Spot bookmaker inefficiencies

### Bankroll Management
- **Kelly Criterion Calculator**: Optimal stake sizing based on edge
- **Fractional Kelly Support**: Conservative betting (1/4 Kelly, 1/2 Kelly)
- **Percentage-based Staking**: Bet fixed percentage of current bankroll
- **Maximum Stake Limits**: Protect against over-exposure

### Notifications & Alerts
- **Console Notifications**: Real-time terminal alerts
- **Email Alerts**: SMTP-based email notifications
- **Telegram Bot**: Instant mobile notifications
- **Webhook Support**: Integration with custom systems

### Data & Reporting
- **SQLite Database**: Historical tracking of all opportunities
- **CSV Export**: Export data for external analysis
- **Performance Statistics**: Track success rates and profitability
- **Detailed Reports**: Comprehensive opportunity analysis

### Web Interface
- **Live Dashboard**: Real-time monitoring interface
- **WebSocket Updates**: Instant push notifications
- **Visual Analytics**: Charts and graphs (coming soon)
- **Mobile Responsive**: Works on all devices

### Advanced Calculators
- **Kelly Criterion**: Optimal bet sizing
- **Value Betting**: Expected value calculations
- **Hedging Calculator**: Lock in profits or minimize losses
- **Free Bet Conversion**: Matched betting optimization
- **Dutching**: Multi-selection betting
- **Strategy Simulator**: Monte Carlo bankroll simulation

## 📋 Requirements

- Python 3.8+
- The Odds API key (free tier available)
- Internet connection for live data

## 🚀 Installation

### 1. Clone or Download

```bash
# Download files to your working directory
cd your-arbitrage-folder
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get API Key (Optional but Recommended)

1. Visit [The Odds API](https://the-odds-api.com)
2. Sign up for a free account
3. Get your API key (500 free requests/month)

## 💻 Usage

### Basic Command Line Interface

Run the main program:

```bash
python sports_arbitrage_finder.py
```

You'll see an interactive menu:

```
1. Scan for arbitrage opportunities (one-time)
2. Start live monitoring
3. Stop live monitoring
4. View statistics
5. Export opportunities to CSV
6. Configure settings
7. Exit
```

### Web Dashboard

Launch the web interface:

```bash
python web_dashboard.py
```

Then open your browser to: `http://localhost:5000`

The dashboard provides:
- Real-time opportunity detection
- Live monitoring controls
- Statistics visualization
- Interactive opportunity cards

### Advanced Calculator

Run betting calculators:

```bash
python betting_calculator.py
```

This demonstrates:
- Kelly Criterion calculations
- Value betting analysis
- Hedging strategies
- Free bet conversion
- Dutching calculations
- Strategy comparisons

## 🔧 Configuration

### API Configuration

Edit the `config` dictionary in `sports_arbitrage_finder.py`:

```python
config = {
    'notifications': {
        'enabled': ['console', 'telegram'],  # Enable notification methods
        'telegram': {
            'bot_token': 'YOUR_BOT_TOKEN',
            'chat_id': 'YOUR_CHAT_ID'
        },
        'email': {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'from_email': 'your_email@gmail.com',
            'to_email': 'recipient@gmail.com',
            'username': 'your_email@gmail.com',
            'password': 'your_app_password'
        }
    },
    'bankroll': {
        'total_bankroll': 10000.0,
        'max_stake_percentage': 5.0,  # Max 5% per opportunity
        'min_profit_threshold': 0.5,  # Minimum 0.5% profit
        'kelly_criterion': False,
        'conservative_kelly': 0.25
    }
}
```

### Telegram Notifications Setup

1. Create a bot via [@BotFather](https://t.me/botfather)
2. Get your bot token
3. Get your chat ID from [@userinfobot](https://t.me/userinfobot)
4. Add to config

### Email Notifications Setup

For Gmail:
1. Enable 2-factor authentication
2. Generate an "App Password"
3. Use this password in the config

## 📊 Understanding the Output

### Opportunity Report

```
[1] Los Angeles Lakers vs Golden State Warriors
    Sport: basketball_nba | Market: h2h
    💰 Profit: 1.23% | Risk Score: 3.5/10
    🕐 Event Time: 2026-02-03T01:00:00Z

    Recommended Stakes (Max: $500.00):
      • Los Angeles Lakers @ 2.15 on DraftKings
        Stake: $233.72 → Return: $502.50
      • Golden State Warriors @ 1.95 on FanDuel
        Stake: $266.28 → Return: $519.25

    Total Stake: $500.00
    Guaranteed Profit: $2.50
    ROI: 0.50%
```

### Key Metrics

- **Profit %**: Guaranteed profit as percentage of total stake
- **Risk Score**: 0-3 = Low, 4-6 = Medium, 7-10 = High
- **Stake %**: Percentage of total to bet on each outcome
- **ROI**: Return on investment

## 🎲 Betting Strategies Explained

### 1. Arbitrage Betting (Sure Bets)

Bet on all outcomes of an event across different bookmakers to guarantee profit.

**Example:**
- Team A @ 2.15 (DraftKings)
- Team B @ 1.95 (FanDuel)
- Total implied probability: 97.3%
- Arbitrage exists: 2.7% profit

### 2. Value Betting

Bet when bookmaker odds are higher than true probability suggests.

**Example:**
- Team has 55% true chance of winning
- Bookmaker offers 2.10 odds (47.6% implied)
- Expected Value: +15.5%

### 3. Middle Betting

Find spread discrepancies where both bets can win.

**Example:**
- Lakers -3 @ 1.91 (Book A)
- Warriors +3.5 @ 1.91 (Book B)
- If Lakers win by exactly 3, you push one and win one
- If Lakers win by 3.5+, both bets win!

### 4. Kelly Criterion

Mathematical formula for optimal bet sizing.

**Formula:** `f* = (bp - q) / b`
- f* = fraction of bankroll to bet
- b = net odds (decimal odds - 1)
- p = probability of winning
- q = probability of losing (1 - p)

### 5. Hedging

Lock in profit by betting against your original bet.

**Example:**
- Placed $100 on Team A @ 5.0 in a futures bet
- Team A makes finals, now @ 1.5 to win
- Hedge with $267 on Team B @ 1.5
- Guaranteed profit either way

## 📈 Performance Tracking

The system automatically tracks:
- Total opportunities found
- Average profit percentage
- Best/worst opportunities
- Historical performance

Access via:
```python
stats = finder.db.get_statistics(days=30)
```

## ⚠️ Important Notes

### Legal & Ethical Considerations

1. **Check Local Laws**: Sports betting laws vary by jurisdiction
2. **Bookmaker Rules**: Read terms of service carefully
3. **Account Limits**: Bookmakers may limit successful arbitrage bettors
4. **Responsible Gambling**: Never bet more than you can afford to lose

### Risk Factors

1. **Odds Changes**: Odds can change before all bets are placed
2. **Bet Cancellations**: Bookmakers may cancel bets
3. **Account Restrictions**: Successful arbers may face limits
4. **Human Error**: Double-check all bets before placing
5. **Time Delays**: Events may start before hedging is complete

### Best Practices

1. **Start Small**: Test with minimum stakes first
2. **Use Multiple Accounts**: Have verified accounts ready
3. **Fast Execution**: Place bets quickly when opportunities arise
4. **Keep Records**: Track all bets and outcomes
5. **Manage Bankroll**: Never risk your entire bankroll
6. **Stay Informed**: Monitor for rule changes and updates

## 🔍 Troubleshooting

### API Issues

**Error: "No API key provided"**
- Solution: Set your API key or use sample data for testing

**Error: "Rate limit exceeded"**
- Solution: Reduce scanning frequency or upgrade API plan

### Database Issues

**Error: "Database locked"**
- Solution: Close other instances of the program

### Notification Issues

**Telegram not working**
- Check bot token and chat ID
- Ensure bot has been started via Telegram

**Email not sending**
- Verify SMTP credentials
- For Gmail, use App Password, not regular password

## 📚 Advanced Usage Examples

### Custom Sports Filter

```python
# Monitor specific sports only
finder.start_live_monitoring(
    sports=['basketball_nba', 'soccer_epl'],
    interval=30  # Check every 30 seconds
)
```

### Export Opportunities

```python
events = finder.fetch_odds(sport='upcoming')
opportunities = finder.find_all_opportunities(events)
finder.export_opportunities_csv(opportunities, 'my_opps.csv')
```

### Calculate Optimal Stakes

```python
stakes_info = finder.calculate_optimal_stakes(opportunity)
print(f"Total to stake: ${stakes_info['total_stake']}")
print(f"Guaranteed profit: ${stakes_info['guaranteed_profit']}")
```

## 🤝 Contributing

Feel free to:
- Report bugs
- Suggest features
- Submit improvements
- Share successful strategies

## 📄 License

This code is provided for educational purposes. Users are responsible for compliance with local laws and bookmaker terms of service.

## ⚡ Quick Start Example

```python
from sports_arbitrage_finder import AdvancedArbitrageFinder

# Initialize
config = {
    'bankroll': {'total_bankroll': 1000, 'max_stake_percentage': 5}
}
finder = AdvancedArbitrageFinder(api_key='YOUR_KEY', config=config)

# Scan for opportunities
events = finder.fetch_odds(sport='upcoming')
opportunities = finder.find_all_opportunities(events)

# Display results
if opportunities:
    report = finder.generate_report(opportunities)
    print(report)
else:
    print("No arbitrage opportunities found")
```

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Consult The Odds API documentation
4. Test with sample data first

## 🎓 Learning Resources

- [The Odds API Documentation](https://the-odds-api.com/liveapi/guides/v4/)
- [Kelly Criterion Explained](https://en.wikipedia.org/wiki/Kelly_criterion)
- [Arbitrage Betting Guide](https://www.investopedia.com/terms/a/arbitrage.asp)
- [Expected Value in Betting](https://www.pinnacle.com/en/betting-articles/betting-strategy/expected-value-in-betting)

---

**Disclaimer**: This software is for educational purposes only. Sports betting involves risk. Only bet what you can afford to lose. Check your local laws regarding sports betting. The authors are not responsible for any losses incurred.

## 🌟 Features Roadmap

- [ ] Machine learning for probability estimation
- [ ] Automated bet placement (with manual confirmation)
- [ ] Discord bot integration
- [ ] Mobile app
- [ ] Advanced charting and analytics
- [ ] Multi-currency support
- [ ] Tax calculation tools
- [ ] Profit/loss tracking per bookmaker

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: Active Development
