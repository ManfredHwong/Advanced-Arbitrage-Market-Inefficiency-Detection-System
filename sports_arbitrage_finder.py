"""
Advanced Sports Betting Arbitrage Finder
Features: Real-time monitoring, notifications, spread analysis, bankroll management,
historical tracking, and multi-market support
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict
import threading
import sqlite3
from enum import Enum
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('arbitrage_finder.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MarketType(Enum):
    """Supported market types"""
    MONEYLINE = 'h2h'
    SPREAD = 'spreads'
    TOTALS = 'totals'
    ALTERNATE_SPREAD = 'alternate_spreads'
    ALTERNATE_TOTALS = 'alternate_totals'


class NotificationType(Enum):
    """Types of notifications"""
    CONSOLE = 'console'
    EMAIL = 'email'
    TELEGRAM = 'telegram'
    WEBHOOK = 'webhook'


@dataclass
class ArbitrageOpportunity:
    """Data class for arbitrage opportunities"""
    event_id: str
    event_name: str
    sport: str
    commence_time: str
    market_type: str
    profit_percentage: float
    total_implied_probability: float
    bets: List[Dict]
    timestamp: str
    expected_value: float = 0.0
    risk_score: float = 0.0
    
    def to_dict(self):
        return asdict(self)


@dataclass
class BankrollSettings:
    """Bankroll management settings"""
    total_bankroll: float
    max_stake_percentage: float = 5.0  # Max % of bankroll per opportunity
    min_profit_threshold: float = 0.5  # Minimum profit % to consider
    kelly_criterion: bool = False  # Use Kelly Criterion for stake sizing
    conservative_kelly: float = 0.25  # Fraction of Kelly to use


class DatabaseManager:
    """Manage SQLite database for tracking opportunities and bets"""
    
    def __init__(self, db_path: str = 'arbitrage_history.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Opportunities table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT,
                event_name TEXT,
                sport TEXT,
                market_type TEXT,
                profit_percentage REAL,
                timestamp TEXT,
                status TEXT DEFAULT 'found',
                bets_json TEXT
            )
        ''')
        
        # Placed bets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS placed_bets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                opportunity_id INTEGER,
                bookmaker TEXT,
                outcome TEXT,
                odds REAL,
                stake REAL,
                potential_return REAL,
                timestamp TEXT,
                result TEXT DEFAULT 'pending',
                FOREIGN KEY (opportunity_id) REFERENCES opportunities(id)
            )
        ''')
        
        # Performance tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                opportunities_found INTEGER,
                bets_placed INTEGER,
                total_staked REAL,
                total_returned REAL,
                profit REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_opportunity(self, opp: ArbitrageOpportunity):
        """Save an arbitrage opportunity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO opportunities 
            (event_id, event_name, sport, market_type, profit_percentage, timestamp, bets_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            opp.event_id,
            opp.event_name,
            opp.sport,
            opp.market_type,
            opp.profit_percentage,
            opp.timestamp,
            json.dumps(opp.bets)
        ))
        
        conn.commit()
        opp_id = cursor.lastrowid
        conn.close()
        return opp_id
    
    def get_recent_opportunities(self, hours: int = 24) -> List[Dict]:
        """Get opportunities from the last N hours"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = (datetime.now() - timedelta(hours=hours)).isoformat()
        cursor.execute('''
            SELECT * FROM opportunities 
            WHERE timestamp > ?
            ORDER BY profit_percentage DESC
        ''', (since,))
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_statistics(self, days: int = 30) -> Dict:
        """Get performance statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_opportunities,
                AVG(profit_percentage) as avg_profit,
                MAX(profit_percentage) as max_profit,
                MIN(profit_percentage) as min_profit
            FROM opportunities
            WHERE timestamp > ?
        ''', (since,))
        
        stats = cursor.fetchone()
        conn.close()
        
        return {
            'total_opportunities': stats[0],
            'avg_profit': stats[1],
            'max_profit': stats[2],
            'min_profit': stats[3]
        }


class NotificationManager:
    """Handle various notification methods"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.enabled_methods = config.get('enabled', [NotificationType.CONSOLE.value])
    
    def send_notification(self, opportunity: ArbitrageOpportunity):
        """Send notification about an arbitrage opportunity"""
        for method in self.enabled_methods:
            if method == NotificationType.CONSOLE.value:
                self._console_notification(opportunity)
            elif method == NotificationType.EMAIL.value:
                self._email_notification(opportunity)
            elif method == NotificationType.TELEGRAM.value:
                self._telegram_notification(opportunity)
            elif method == NotificationType.WEBHOOK.value:
                self._webhook_notification(opportunity)
    
    def _console_notification(self, opp: ArbitrageOpportunity):
        """Print to console"""
        print(f"\n🔔 NEW ARBITRAGE OPPORTUNITY!")
        print(f"Event: {opp.event_name}")
        print(f"Profit: {opp.profit_percentage:.2f}%")
        print(f"Market: {opp.market_type}")
    
    def _email_notification(self, opp: ArbitrageOpportunity):
        """Send email notification"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            email_config = self.config.get('email', {})
            if not email_config:
                return
            
            msg = MIMEText(f"""
            New Arbitrage Opportunity Found!
            
            Event: {opp.event_name}
            Profit: {opp.profit_percentage:.2f}%
            Market: {opp.market_type}
            Time: {opp.commence_time}
            
            Bets:
            {json.dumps(opp.bets, indent=2)}
            """)
            
            msg['Subject'] = f'Arbitrage Alert: {opp.profit_percentage:.2f}% profit'
            msg['From'] = email_config.get('from_email')
            msg['To'] = email_config.get('to_email')
            
            with smtplib.SMTP(email_config.get('smtp_server'), email_config.get('smtp_port', 587)) as server:
                server.starttls()
                server.login(email_config.get('username'), email_config.get('password'))
                server.send_message(msg)
            
            logger.info("Email notification sent successfully")
        except Exception as e:
            logger.error(f"Error sending email: {e}")
    
    def _telegram_notification(self, opp: ArbitrageOpportunity):
        """Send Telegram notification"""
        try:
            telegram_config = self.config.get('telegram', {})
            bot_token = telegram_config.get('bot_token')
            chat_id = telegram_config.get('chat_id')
            
            if not bot_token or not chat_id:
                return
            
            message = f"""
🚨 *New Arbitrage Opportunity!*

*Event:* {opp.event_name}
*Profit:* {opp.profit_percentage:.2f}%
*Market:* {opp.market_type}
*Time:* {opp.commence_time}

*Bets:*
"""
            for bet in opp.bets:
                message += f"\n• {bet['outcome']} @ {bet['odds']:.2f} on {bet['bookmaker']} ({bet['stake_percentage']:.2f}%)"
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, data=data)
            response.raise_for_status()
            logger.info("Telegram notification sent successfully")
        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
    
    def _webhook_notification(self, opp: ArbitrageOpportunity):
        """Send webhook notification"""
        try:
            webhook_url = self.config.get('webhook', {}).get('url')
            if not webhook_url:
                return
            
            response = requests.post(webhook_url, json=opp.to_dict())
            response.raise_for_status()
            logger.info("Webhook notification sent successfully")
        except Exception as e:
            logger.error(f"Error sending webhook notification: {e}")


class OddsComparator:
    """Advanced odds comparison and analysis"""
    
    @staticmethod
    def calculate_arbitrage(odds: List[float]) -> Tuple[bool, float, List[float]]:
        """Calculate if there's an arbitrage opportunity"""
        implied_probs = [1/odd for odd in odds]
        total_prob = sum(implied_probs)
        
        is_arbitrage = total_prob < 1.0
        profit_pct = ((1 / total_prob) - 1) * 100
        stake_percentages = [prob / total_prob for prob in implied_probs]
        
        return is_arbitrage, profit_pct, stake_percentages
    
    @staticmethod
    def calculate_expected_value(odds: float, true_probability: float) -> float:
        """Calculate expected value of a bet"""
        return (odds * true_probability) - 1
    
    @staticmethod
    def calculate_kelly_stake(odds: float, win_probability: float, bankroll: float) -> float:
        """Calculate Kelly Criterion stake"""
        q = 1 - win_probability
        kelly_fraction = (odds * win_probability - q) / odds
        return max(0, kelly_fraction * bankroll)
    
    @staticmethod
    def compare_spreads(spread_data: List[Dict]) -> Dict:
        """Find discrepancies in spread betting"""
        discrepancies = []
        
        for i, spread1 in enumerate(spread_data):
            for spread2 in spread_data[i+1:]:
                if spread1['bookmaker'] == spread2['bookmaker']:
                    continue
                
                # Check if spreads create arbitrage
                point_diff = abs(spread1['point'] - spread2['point'])
                if point_diff >= 0.5:  # Significant difference
                    discrepancies.append({
                        'bookmaker1': spread1['bookmaker'],
                        'bookmaker2': spread2['bookmaker'],
                        'point_difference': point_diff,
                        'odds1': spread1['odds'],
                        'odds2': spread2['odds']
                    })
        
        return discrepancies
    
    @staticmethod
    def find_middle_opportunities(spreads: List[Dict]) -> List[Dict]:
        """Find 'middling' opportunities where both bets can win"""
        middles = []
        
        for i, spread1 in enumerate(spreads):
            for spread2 in spreads[i+1:]:
                if spread1['bookmaker'] == spread2['bookmaker']:
                    continue
                
                # Check if there's a gap between spreads
                if spread1['side'] != spread2['side']:
                    point1 = spread1['point']
                    point2 = spread2['point']
                    
                    # If spreads cross, there's a middle opportunity
                    if (spread1['side'] == 'home' and point1 < -point2) or \
                       (spread1['side'] == 'away' and point2 < -point1):
                        middles.append({
                            'bookmaker1': spread1['bookmaker'],
                            'bookmaker2': spread2['bookmaker'],
                            'spread1': point1,
                            'spread2': point2,
                            'odds1': spread1['odds'],
                            'odds2': spread2['odds'],
                            'middle_range': abs(point1 + point2)
                        })
        
        return middles


class AdvancedArbitrageFinder:
    """Main arbitrage finder with advanced features"""
    
    def __init__(self, api_key: str = None, config: Dict = None):
        self.api_key = api_key
        self.base_url = "https://api.the-odds-api.com/v4"
        self.config = config or {}
        
        # Initialize components
        self.db = DatabaseManager()
        self.notifier = NotificationManager(self.config.get('notifications', {}))
        self.comparator = OddsComparator()
        self.bankroll = BankrollSettings(**self.config.get('bankroll', {}))
        
        # Tracking
        self.seen_opportunities = set()
        self.is_monitoring = False
        self.monitor_thread = None
        
        # Cache for odds data
        self.odds_cache = {}
        self.cache_expiry = 60  # seconds
        
    def fetch_odds(self, sport: str = 'upcoming', markets: List[str] = None, 
                   regions: List[str] = None) -> List[Dict]:
        """Fetch odds with caching"""
        if markets is None:
            markets = ['h2h', 'spreads', 'totals']
        if regions is None:
            regions = ['us', 'uk', 'eu', 'au']
        
        cache_key = f"{sport}_{','.join(markets)}_{','.join(regions)}"
        
        # Check cache
        if cache_key in self.odds_cache:
            cached_data, cached_time = self.odds_cache[cache_key]
            if time.time() - cached_time < self.cache_expiry:
                return cached_data
        
        if not self.api_key:
            logger.warning("No API key provided, using sample data")
            return self._get_sample_data()
        
        url = f"{self.base_url}/sports/{sport}/odds/"
        params = {
            'apiKey': self.api_key,
            'regions': ','.join(regions),
            'markets': ','.join(markets),
            'oddsFormat': 'decimal'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Update cache
            self.odds_cache[cache_key] = (data, time.time())
            
            logger.info(f"Fetched odds for {len(data)} events")
            return data
        except Exception as e:
            logger.error(f"Error fetching odds: {e}")
            return []
    
    def find_all_opportunities(self, events_data: List[Dict]) -> List[ArbitrageOpportunity]:
        """Find all types of arbitrage opportunities"""
        opportunities = []
        
        for event in events_data:
            # Moneyline arbitrage
            moneyline_opps = self._find_moneyline_arbitrage(event)
            opportunities.extend(moneyline_opps)
            
            # Spread arbitrage
            spread_opps = self._find_spread_arbitrage(event)
            opportunities.extend(spread_opps)
            
            # Totals arbitrage
            totals_opps = self._find_totals_arbitrage(event)
            opportunities.extend(totals_opps)
            
            # Middle opportunities
            middle_opps = self._find_middle_opportunities(event)
            opportunities.extend(middle_opps)
        
        # Filter by minimum profit threshold
        filtered_opps = [
            opp for opp in opportunities 
            if opp.profit_percentage >= self.bankroll.min_profit_threshold
        ]
        
        # Calculate risk scores
        for opp in filtered_opps:
            opp.risk_score = self._calculate_risk_score(opp)
        
        return filtered_opps
    
    def _find_moneyline_arbitrage(self, event: Dict) -> List[ArbitrageOpportunity]:
        """Find moneyline (head-to-head) arbitrage"""
        opportunities = []
        bookmakers = event.get('bookmakers', [])
        
        if len(bookmakers) < 2:
            return opportunities
        
        # Collect all moneyline odds
        h2h_odds = defaultdict(list)
        
        for bookmaker in bookmakers:
            for market in bookmaker.get('markets', []):
                if market['key'] != 'h2h':
                    continue
                
                for outcome in market['outcomes']:
                    h2h_odds[outcome['name']].append({
                        'bookmaker': bookmaker['title'],
                        'odds': outcome['price']
                    })
        
        # Find best odds for each outcome
        outcome_names = list(h2h_odds.keys())
        if len(outcome_names) < 2:
            return opportunities
        
        best_odds = {}
        for outcome_name in outcome_names:
            best = max(h2h_odds[outcome_name], key=lambda x: x['odds'])
            best_odds[outcome_name] = best
        
        # Calculate arbitrage
        odds_values = [best_odds[name]['odds'] for name in outcome_names]
        is_arb, profit_pct, stake_pcts = self.comparator.calculate_arbitrage(odds_values)
        
        if is_arb:
            opp = ArbitrageOpportunity(
                event_id=event.get('id', 'unknown'),
                event_name=f"{event['home_team']} vs {event['away_team']}",
                sport=event.get('sport_key', 'unknown'),
                commence_time=event.get('commence_time', 'unknown'),
                market_type='h2h',
                profit_percentage=profit_pct,
                total_implied_probability=sum([1/best_odds[name]['odds'] for name in outcome_names]),
                bets=[
                    {
                        'outcome': outcome_names[i],
                        'bookmaker': best_odds[outcome_names[i]]['bookmaker'],
                        'odds': best_odds[outcome_names[i]]['odds'],
                        'stake_percentage': stake_pcts[i] * 100
                    }
                    for i in range(len(outcome_names))
                ],
                timestamp=datetime.now().isoformat()
            )
            opportunities.append(opp)
        
        return opportunities
    
    def _find_spread_arbitrage(self, event: Dict) -> List[ArbitrageOpportunity]:
        """Find spread betting arbitrage"""
        opportunities = []
        bookmakers = event.get('bookmakers', [])
        
        if len(bookmakers) < 2:
            return opportunities
        
        # Collect spread data
        spread_data = defaultdict(lambda: defaultdict(list))
        
        for bookmaker in bookmakers:
            for market in bookmaker.get('markets', []):
                if market['key'] != 'spreads':
                    continue
                
                for outcome in market['outcomes']:
                    point = outcome.get('point', 0)
                    spread_data[outcome['name']][point].append({
                        'bookmaker': bookmaker['title'],
                        'odds': outcome['price'],
                        'point': point
                    })
        
        # Check for arbitrage at each point value
        for team, points_dict in spread_data.items():
            for point, odds_list in points_dict.items():
                # Find opposing spread
                opposing_team = [t for t in spread_data.keys() if t != team][0] if len(spread_data) > 1 else None
                if not opposing_team:
                    continue
                
                opposing_point = -point
                if opposing_point not in spread_data[opposing_team]:
                    continue
                
                # Get best odds for each side
                best_odds_team = max(odds_list, key=lambda x: x['odds'])
                best_odds_opp = max(spread_data[opposing_team][opposing_point], 
                                   key=lambda x: x['odds'])
                
                # Calculate arbitrage
                odds_values = [best_odds_team['odds'], best_odds_opp['odds']]
                is_arb, profit_pct, stake_pcts = self.comparator.calculate_arbitrage(odds_values)
                
                if is_arb:
                    opp = ArbitrageOpportunity(
                        event_id=event.get('id', 'unknown'),
                        event_name=f"{event['home_team']} vs {event['away_team']}",
                        sport=event.get('sport_key', 'unknown'),
                        commence_time=event.get('commence_time', 'unknown'),
                        market_type=f'spreads ({point:+.1f})',
                        profit_percentage=profit_pct,
                        total_implied_probability=sum([1/o for o in odds_values]),
                        bets=[
                            {
                                'outcome': f"{team} {point:+.1f}",
                                'bookmaker': best_odds_team['bookmaker'],
                                'odds': best_odds_team['odds'],
                                'stake_percentage': stake_pcts[0] * 100
                            },
                            {
                                'outcome': f"{opposing_team} {opposing_point:+.1f}",
                                'bookmaker': best_odds_opp['bookmaker'],
                                'odds': best_odds_opp['odds'],
                                'stake_percentage': stake_pcts[1] * 100
                            }
                        ],
                        timestamp=datetime.now().isoformat()
                    )
                    opportunities.append(opp)
        
        return opportunities
    
    def _find_totals_arbitrage(self, event: Dict) -> List[ArbitrageOpportunity]:
        """Find over/under totals arbitrage"""
        opportunities = []
        bookmakers = event.get('bookmakers', [])
        
        if len(bookmakers) < 2:
            return opportunities
        
        # Collect totals data
        totals_data = defaultdict(lambda: {'over': [], 'under': []})
        
        for bookmaker in bookmakers:
            for market in bookmaker.get('markets', []):
                if market['key'] != 'totals':
                    continue
                
                for outcome in market['outcomes']:
                    point = outcome.get('point', 0)
                    side = outcome['name'].lower()
                    
                    totals_data[point][side].append({
                        'bookmaker': bookmaker['title'],
                        'odds': outcome['price'],
                        'point': point
                    })
        
        # Check for arbitrage at each total
        for total_points, sides in totals_data.items():
            if not sides['over'] or not sides['under']:
                continue
            
            best_over = max(sides['over'], key=lambda x: x['odds'])
            best_under = max(sides['under'], key=lambda x: x['odds'])
            
            # Calculate arbitrage
            odds_values = [best_over['odds'], best_under['odds']]
            is_arb, profit_pct, stake_pcts = self.comparator.calculate_arbitrage(odds_values)
            
            if is_arb:
                opp = ArbitrageOpportunity(
                    event_id=event.get('id', 'unknown'),
                    event_name=f"{event['home_team']} vs {event['away_team']}",
                    sport=event.get('sport_key', 'unknown'),
                    commence_time=event.get('commence_time', 'unknown'),
                    market_type=f'totals ({total_points})',
                    profit_percentage=profit_pct,
                    total_implied_probability=sum([1/o for o in odds_values]),
                    bets=[
                        {
                            'outcome': f"Over {total_points}",
                            'bookmaker': best_over['bookmaker'],
                            'odds': best_over['odds'],
                            'stake_percentage': stake_pcts[0] * 100
                        },
                        {
                            'outcome': f"Under {total_points}",
                            'bookmaker': best_under['bookmaker'],
                            'odds': best_under['odds'],
                            'stake_percentage': stake_pcts[1] * 100
                        }
                    ],
                    timestamp=datetime.now().isoformat()
                )
                opportunities.append(opp)
        
        return opportunities
    
    def _find_middle_opportunities(self, event: Dict) -> List[ArbitrageOpportunity]:
        """Find middle betting opportunities"""
        # This is a more advanced strategy - returning empty for now
        # Can be expanded to find scenarios where both bets can win
        return []
    
    def _calculate_risk_score(self, opp: ArbitrageOpportunity) -> float:
        """Calculate risk score for an opportunity (0-10, lower is better)"""
        risk_score = 0.0
        
        # Factor 1: Number of bookmakers (more = more risk of one canceling)
        num_bookmakers = len(set(bet['bookmaker'] for bet in opp.bets))
        risk_score += num_bookmakers * 0.5
        
        # Factor 2: Profit margin (lower = higher risk)
        if opp.profit_percentage < 1.0:
            risk_score += 3.0
        elif opp.profit_percentage < 2.0:
            risk_score += 1.5
        
        # Factor 3: Time until event (closer = higher risk of odds change)
        try:
            event_time = datetime.fromisoformat(opp.commence_time.replace('Z', '+00:00'))
            hours_until = (event_time - datetime.now()).total_seconds() / 3600
            if hours_until < 1:
                risk_score += 4.0
            elif hours_until < 6:
                risk_score += 2.0
            elif hours_until < 24:
                risk_score += 1.0
        except:
            risk_score += 2.0
        
        # Factor 4: Total implied probability (closer to 100% = lower risk)
        prob_diff = abs(1.0 - opp.total_implied_probability)
        risk_score += prob_diff * 5.0
        
        return min(10.0, risk_score)
    
    def calculate_optimal_stakes(self, opp: ArbitrageOpportunity) -> Dict:
        """Calculate optimal stake amounts based on bankroll settings"""
        max_stake = self.bankroll.total_bankroll * (self.bankroll.max_stake_percentage / 100)
        
        stakes = {}
        for bet in opp.bets:
            stake_pct = bet['stake_percentage'] / 100
            stake_amount = max_stake * stake_pct
            
            stakes[bet['outcome']] = {
                'bookmaker': bet['bookmaker'],
                'odds': bet['odds'],
                'stake': round(stake_amount, 2),
                'potential_return': round(stake_amount * bet['odds'], 2)
            }
        
        total_stake = sum(s['stake'] for s in stakes.values())
        guaranteed_return = stakes[list(stakes.keys())[0]]['potential_return']
        guaranteed_profit = guaranteed_return - total_stake
        
        return {
            'stakes': stakes,
            'total_stake': round(total_stake, 2),
            'guaranteed_return': round(guaranteed_return, 2),
            'guaranteed_profit': round(guaranteed_profit, 2),
            'roi': round((guaranteed_profit / total_stake) * 100, 2)
        }
    
    def start_live_monitoring(self, sports: List[str] = None, interval: int = 60):
        """Start live monitoring for arbitrage opportunities"""
        if sports is None:
            sports = ['upcoming']
        
        self.is_monitoring = True
        
        def monitor():
            logger.info(f"Starting live monitoring (interval: {interval}s)")
            
            while self.is_monitoring:
                try:
                    for sport in sports:
                        events = self.fetch_odds(sport)
                        opportunities = self.find_all_opportunities(events)
                        
                        for opp in opportunities:
                            opp_key = f"{opp.event_id}_{opp.market_type}_{opp.profit_percentage:.2f}"
                            
                            if opp_key not in self.seen_opportunities:
                                self.seen_opportunities.add(opp_key)
                                
                                # Save to database
                                self.db.save_opportunity(opp)
                                
                                # Send notifications
                                self.notifier.send_notification(opp)
                                
                                logger.info(f"New opportunity: {opp.event_name} - {opp.profit_percentage:.2f}%")
                    
                    time.sleep(interval)
                except Exception as e:
                    logger.error(f"Error in monitoring loop: {e}")
                    time.sleep(interval)
        
        self.monitor_thread = threading.Thread(target=monitor, daemon=True)
        self.monitor_thread.start()
    
    def stop_live_monitoring(self):
        """Stop live monitoring"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Live monitoring stopped")
    
    def generate_report(self, opportunities: List[ArbitrageOpportunity]) -> str:
        """Generate a detailed report of opportunities"""
        if not opportunities:
            return "No arbitrage opportunities found."
        
        report = []
        report.append("=" * 100)
        report.append(f"ARBITRAGE OPPORTUNITIES REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 100)
        report.append(f"\nTotal Opportunities Found: {len(opportunities)}")
        report.append(f"Average Profit: {sum(o.profit_percentage for o in opportunities) / len(opportunities):.2f}%")
        report.append(f"Best Opportunity: {max(opportunities, key=lambda x: x.profit_percentage).profit_percentage:.2f}%")
        report.append("\n" + "=" * 100)
        
        # Sort by profit percentage
        sorted_opps = sorted(opportunities, key=lambda x: x.profit_percentage, reverse=True)
        
        for i, opp in enumerate(sorted_opps, 1):
            report.append(f"\n[{i}] {opp.event_name}")
            report.append(f"    Sport: {opp.sport} | Market: {opp.market_type}")
            report.append(f"    💰 Profit: {opp.profit_percentage:.2f}% | Risk Score: {opp.risk_score:.1f}/10")
            report.append(f"    🕐 Event Time: {opp.commence_time}")
            
            # Calculate stakes
            stakes_info = self.calculate_optimal_stakes(opp)
            report.append(f"\n    Recommended Stakes (Max: ${self.bankroll.total_bankroll * self.bankroll.max_stake_percentage / 100:.2f}):")
            
            for outcome, stake_data in stakes_info['stakes'].items():
                report.append(f"      • {outcome:30} @ {stake_data['odds']:.2f} on {stake_data['bookmaker']:15}")
                report.append(f"        Stake: ${stake_data['stake']:8.2f} → Return: ${stake_data['potential_return']:8.2f}")
            
            report.append(f"\n    Total Stake: ${stakes_info['total_stake']:.2f}")
            report.append(f"    Guaranteed Profit: ${stakes_info['guaranteed_profit']:.2f}")
            report.append(f"    ROI: {stakes_info['roi']:.2f}%")
            report.append("\n" + "-" * 100)
        
        return "\n".join(report)
    
    def export_opportunities_csv(self, opportunities: List[ArbitrageOpportunity], filename: str):
        """Export opportunities to CSV file"""
        import csv
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Event', 'Sport', 'Market', 'Profit %', 'Risk Score', 
                'Event Time', 'Bet 1 Outcome', 'Bet 1 Bookmaker', 'Bet 1 Odds',
                'Bet 2 Outcome', 'Bet 2 Bookmaker', 'Bet 2 Odds'
            ])
            
            for opp in opportunities:
                row = [
                    opp.event_name,
                    opp.sport,
                    opp.market_type,
                    f"{opp.profit_percentage:.2f}",
                    f"{opp.risk_score:.1f}",
                    opp.commence_time
                ]
                
                for bet in opp.bets[:2]:  # First two bets
                    row.extend([bet['outcome'], bet['bookmaker'], f"{bet['odds']:.2f}"])
                
                writer.writerow(row)
        
        logger.info(f"Exported {len(opportunities)} opportunities to {filename}")
    
    def _get_sample_data(self):
        """Enhanced sample data for testing"""
        return [
            {
                'id': 'sample_1',
                'sport_key': 'basketball_nba',
                'home_team': 'Los Angeles Lakers',
                'away_team': 'Golden State Warriors',
                'commence_time': (datetime.now() + timedelta(hours=3)).isoformat(),
                'bookmakers': [
                    {
                        'title': 'DraftKings',
                        'markets': [
                            {
                                'key': 'h2h',
                                'outcomes': [
                                    {'name': 'Los Angeles Lakers', 'price': 2.15},
                                    {'name': 'Golden State Warriors', 'price': 1.80}
                                ]
                            },
                            {
                                'key': 'spreads',
                                'outcomes': [
                                    {'name': 'Los Angeles Lakers', 'price': 1.91, 'point': -3.5},
                                    {'name': 'Golden State Warriors', 'price': 1.91, 'point': 3.5}
                                ]
                            },
                            {
                                'key': 'totals',
                                'outcomes': [
                                    {'name': 'Over', 'price': 1.87, 'point': 220.5},
                                    {'name': 'Under', 'price': 1.95, 'point': 220.5}
                                ]
                            }
                        ]
                    },
                    {
                        'title': 'FanDuel',
                        'markets': [
                            {
                                'key': 'h2h',
                                'outcomes': [
                                    {'name': 'Los Angeles Lakers', 'price': 2.00},
                                    {'name': 'Golden State Warriors', 'price': 1.91}
                                ]
                            },
                            {
                                'key': 'spreads',
                                'outcomes': [
                                    {'name': 'Los Angeles Lakers', 'price': 1.95, 'point': -3.5},
                                    {'name': 'Golden State Warriors', 'price': 1.87, 'point': 3.5}
                                ]
                            },
                            {
                                'key': 'totals',
                                'outcomes': [
                                    {'name': 'Over', 'price': 1.91, 'point': 220.5},
                                    {'name': 'Under', 'price': 1.91, 'point': 220.5}
                                ]
                            }
                        ]
                    },
                    {
                        'title': 'BetMGM',
                        'markets': [
                            {
                                'key': 'h2h',
                                'outcomes': [
                                    {'name': 'Los Angeles Lakers', 'price': 2.10},
                                    {'name': 'Golden State Warriors', 'price': 1.83}
                                ]
                            }
                        ]
                    }
                ]
            }
        ]


def main():
    """Main execution function with interactive menu"""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║     ADVANCED SPORTS BETTING ARBITRAGE FINDER                      ║
║     Features: Live Monitoring, Multi-Market, Bankroll Management  ║
╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    # Configuration
    config = {
        'notifications': {
            'enabled': ['console'],  # Add 'email', 'telegram', 'webhook' as needed
            'telegram': {
                'bot_token': 'YOUR_BOT_TOKEN',
                'chat_id': 'YOUR_CHAT_ID'
            },
            'email': {
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'from_email': 'your_email@gmail.com',
                'to_email': 'your_email@gmail.com',
                'username': 'your_email@gmail.com',
                'password': 'your_app_password'
            }
        },
        'bankroll': {
            'total_bankroll': 10000.0,
            'max_stake_percentage': 5.0,
            'min_profit_threshold': 0.5,
            'kelly_criterion': False,
            'conservative_kelly': 0.25
        }
    }
    
    # Initialize finder
    api_key = None  # Set your API key here or leave None for sample data
    finder = AdvancedArbitrageFinder(api_key=api_key, config=config)
    
    while True:
        print("\n" + "=" * 70)
        print("MENU:")
        print("1. Scan for arbitrage opportunities (one-time)")
        print("2. Start live monitoring")
        print("3. Stop live monitoring")
        print("4. View statistics")
        print("5. Export opportunities to CSV")
        print("6. Configure settings")
        print("7. Exit")
        print("=" * 70)
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            print("\nFetching odds and scanning for opportunities...")
            events = finder.fetch_odds(sport='upcoming')
            opportunities = finder.find_all_opportunities(events)
            
            if opportunities:
                report = finder.generate_report(opportunities)
                print(report)
                
                # Save to file
                with open('arbitrage_report.txt', 'w') as f:
                    f.write(report)
                print("\n📄 Report saved to arbitrage_report.txt")
            else:
                print("\n❌ No arbitrage opportunities found.")
        
        elif choice == '2':
            interval = input("Enter monitoring interval in seconds (default 60): ").strip()
            interval = int(interval) if interval.isdigit() else 60
            
            finder.start_live_monitoring(sports=['upcoming'], interval=interval)
            print(f"\n✅ Live monitoring started (interval: {interval}s)")
            print("Press Enter to return to menu (monitoring continues in background)...")
            input()
        
        elif choice == '3':
            finder.stop_live_monitoring()
            print("\n✅ Live monitoring stopped")
        
        elif choice == '4':
            stats = finder.db.get_statistics(days=30)
            print("\n" + "=" * 70)
            print("STATISTICS (Last 30 days)")
            print("=" * 70)
            print(f"Total Opportunities Found: {stats['total_opportunities']}")
            print(f"Average Profit: {stats['avg_profit']:.2f}%" if stats['avg_profit'] else "N/A")
            print(f"Best Opportunity: {stats['max_profit']:.2f}%" if stats['max_profit'] else "N/A")
            print(f"Worst Opportunity: {stats['min_profit']:.2f}%" if stats['min_profit'] else "N/A")
        
        elif choice == '5':
            events = finder.fetch_odds(sport='upcoming')
            opportunities = finder.find_all_opportunities(events)
            
            if opportunities:
                filename = f"arbitrage_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                finder.export_opportunities_csv(opportunities, filename)
                print(f"\n✅ Exported to {filename}")
            else:
                print("\n❌ No opportunities to export")
        
        elif choice == '6':
            print("\n" + "=" * 70)
            print("CURRENT SETTINGS")
            print("=" * 70)
            print(f"Total Bankroll: ${finder.bankroll.total_bankroll:.2f}")
            print(f"Max Stake %: {finder.bankroll.max_stake_percentage}%")
            print(f"Min Profit Threshold: {finder.bankroll.min_profit_threshold}%")
            print("\nSettings can be modified in the config dictionary in the code")
        
        elif choice == '7':
            if finder.is_monitoring:
                finder.stop_live_monitoring()
            print("\n👋 Goodbye!")
            break
        
        else:
            print("\n❌ Invalid option")


if __name__ == "__main__":
    main()
