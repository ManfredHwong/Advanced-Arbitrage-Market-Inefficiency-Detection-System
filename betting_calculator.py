"""
Advanced Betting Calculator
Features: Kelly Criterion, Value Betting, Hedging, Bankroll Simulation
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
from dataclasses import dataclass
import json


@dataclass
class BettingScenario:
    """Represents a betting scenario with multiple outcomes"""
    outcomes: List[str]
    odds: List[float]
    true_probabilities: List[float] = None
    
    def __post_init__(self):
        if self.true_probabilities is None:
            # Use implied probabilities if true probabilities not provided
            implied_probs = [1/odd for odd in self.odds]
            total = sum(implied_probs)
            self.true_probabilities = [p/total for p in implied_probs]


class KellyCriterionCalculator:
    """Kelly Criterion stake sizing calculator"""
    
    @staticmethod
    def calculate_kelly_stake(odds: float, win_probability: float, 
                            fractional_kelly: float = 1.0) -> float:
        """
        Calculate Kelly Criterion stake percentage
        
        Args:
            odds: Decimal odds
            win_probability: True probability of winning (0-1)
            fractional_kelly: Fraction of Kelly to use (e.g., 0.5 for half Kelly)
        
        Returns:
            Optimal stake as percentage of bankroll (0-1)
        """
        q = 1 - win_probability
        b = odds - 1  # Net odds (profit per unit stake)
        
        kelly_fraction = (b * win_probability - q) / b
        
        # Apply fractional Kelly
        adjusted_kelly = kelly_fraction * fractional_kelly
        
        # Never bet more than bankroll or negative
        return max(0, min(1, adjusted_kelly))
    
    @staticmethod
    def calculate_optimal_stakes_multiple_outcomes(scenario: BettingScenario,
                                                   fractional_kelly: float = 1.0) -> Dict:
        """
        Calculate optimal stakes for betting on multiple outcomes simultaneously
        (for arbitrage or hedging scenarios)
        """
        stakes = {}
        
        for i, outcome in enumerate(scenario.outcomes):
            stake_pct = KellyCriterionCalculator.calculate_kelly_stake(
                scenario.odds[i],
                scenario.true_probabilities[i],
                fractional_kelly
            )
            stakes[outcome] = stake_pct
        
        return stakes
    
    @staticmethod
    def simulate_kelly_growth(initial_bankroll: float, odds: float, 
                            win_probability: float, num_bets: int = 1000,
                            fractional_kelly: float = 1.0) -> List[float]:
        """
        Simulate bankroll growth using Kelly Criterion
        
        Returns:
            List of bankroll values over time
        """
        bankroll_history = [initial_bankroll]
        current_bankroll = initial_bankroll
        
        for _ in range(num_bets):
            kelly_stake = KellyCriterionCalculator.calculate_kelly_stake(
                odds, win_probability, fractional_kelly
            )
            
            stake_amount = current_bankroll * kelly_stake
            
            # Simulate bet outcome
            if np.random.random() < win_probability:
                # Win
                current_bankroll += stake_amount * (odds - 1)
            else:
                # Loss
                current_bankroll -= stake_amount
            
            bankroll_history.append(current_bankroll)
        
        return bankroll_history


class ValueBettingAnalyzer:
    """Analyze betting value and expected value"""
    
    @staticmethod
    def calculate_expected_value(odds: float, true_probability: float) -> float:
        """
        Calculate expected value (EV) of a bet
        
        Returns:
            EV as decimal (e.g., 0.15 = 15% expected return)
        """
        return (odds * true_probability) - 1
    
    @staticmethod
    def calculate_expected_value_percentage(odds: float, true_probability: float) -> float:
        """Calculate EV as percentage"""
        return ValueBettingAnalyzer.calculate_expected_value(odds, true_probability) * 100
    
    @staticmethod
    def find_value_bets(bookmaker_odds: List[Dict], 
                       true_probabilities: Dict[str, float],
                       min_ev_threshold: float = 0.05) -> List[Dict]:
        """
        Find value bets where bookmaker odds provide positive EV
        
        Args:
            bookmaker_odds: List of dicts with 'outcome', 'bookmaker', 'odds'
            true_probabilities: Dict mapping outcome names to true probabilities
            min_ev_threshold: Minimum EV to consider (e.g., 0.05 = 5%)
        
        Returns:
            List of value betting opportunities
        """
        value_bets = []
        
        for bet_option in bookmaker_odds:
            outcome = bet_option['outcome']
            odds = bet_option['odds']
            
            if outcome not in true_probabilities:
                continue
            
            true_prob = true_probabilities[outcome]
            ev = ValueBettingAnalyzer.calculate_expected_value(odds, true_prob)
            
            if ev >= min_ev_threshold:
                value_bets.append({
                    'outcome': outcome,
                    'bookmaker': bet_option['bookmaker'],
                    'odds': odds,
                    'true_probability': true_prob,
                    'expected_value': ev,
                    'ev_percentage': ev * 100
                })
        
        return sorted(value_bets, key=lambda x: x['expected_value'], reverse=True)
    
    @staticmethod
    def calculate_roi_required_for_profitability(win_rate: float, average_odds: float) -> float:
        """
        Calculate the win rate needed to be profitable at given odds
        
        Args:
            win_rate: Your actual win rate (0-1)
            average_odds: Average odds you're betting at
        
        Returns:
            Required win rate for breakeven
        """
        breakeven_probability = 1 / average_odds
        return breakeven_probability


class HedgingCalculator:
    """Calculate hedging strategies and guaranteed profits"""
    
    @staticmethod
    def calculate_hedge_bet(initial_bet: Dict, hedge_odds: float, 
                          desired_profit: float = None) -> Dict:
        """
        Calculate hedge bet to guarantee profit or minimize loss
        
        Args:
            initial_bet: Dict with 'stake', 'odds', 'outcome'
            hedge_odds: Odds available for hedging bet
            desired_profit: Target profit (if None, maximizes equal profit on both outcomes)
        
        Returns:
            Hedge bet information
        """
        initial_stake = initial_bet['stake']
        initial_odds = initial_bet['odds']
        potential_return = initial_stake * initial_odds
        
        if desired_profit is None:
            # Maximize equal profit on both outcomes
            hedge_stake = (potential_return - initial_stake) / hedge_odds
        else:
            # Calculate hedge to achieve desired profit
            hedge_stake = (potential_return - initial_stake - desired_profit) / (hedge_odds - 1)
        
        # Calculate profits for each outcome
        profit_if_initial_wins = potential_return - initial_stake - hedge_stake
        profit_if_hedge_wins = (hedge_stake * hedge_odds) - initial_stake - hedge_stake
        
        return {
            'hedge_stake': hedge_stake,
            'hedge_odds': hedge_odds,
            'profit_if_initial_wins': profit_if_initial_wins,
            'profit_if_hedge_wins': profit_if_hedge_wins,
            'guaranteed_profit': min(profit_if_initial_wins, profit_if_hedge_wins),
            'total_staked': initial_stake + hedge_stake
        }
    
    @staticmethod
    def calculate_freebet_conversion(freebet_amount: float, back_odds: float, 
                                    lay_odds: float, lay_commission: float = 0.02) -> Dict:
        """
        Calculate optimal freebet conversion (matched betting)
        
        Args:
            freebet_amount: Value of the free bet
            back_odds: Odds at bookmaker (using free bet)
            lay_odds: Lay odds at exchange
            lay_commission: Exchange commission (e.g., 0.02 = 2%)
        
        Returns:
            Conversion details and profit
        """
        # Calculate lay stake
        lay_stake = (freebet_amount * back_odds) / (lay_odds - lay_commission)
        
        # Calculate liability at exchange
        lay_liability = lay_stake * (lay_odds - 1)
        
        # Calculate profits for each outcome
        if_back_wins = (freebet_amount * (back_odds - 1)) - lay_liability
        if_lay_wins = lay_stake * (1 - lay_commission) - 0  # No loss from free bet
        
        # Guaranteed profit (smaller of the two)
        guaranteed_profit = min(if_back_wins, if_lay_wins)
        conversion_rate = (guaranteed_profit / freebet_amount) * 100
        
        return {
            'lay_stake': lay_stake,
            'lay_liability': lay_liability,
            'if_back_wins': if_back_wins,
            'if_lay_wins': if_lay_wins,
            'guaranteed_profit': guaranteed_profit,
            'conversion_rate': conversion_rate
        }


class DutchingCalculator:
    """Calculate dutching stakes (betting on multiple outcomes)"""
    
    @staticmethod
    def calculate_dutch_stakes(total_stake: float, odds: List[float]) -> List[float]:
        """
        Calculate stakes for dutching (equal profit on all outcomes)
        
        Args:
            total_stake: Total amount to bet
            odds: List of odds for each selection
        
        Returns:
            List of stakes for each selection
        """
        # Calculate the sum of reciprocals
        reciprocal_sum = sum(1/odd for odd in odds)
        
        # Calculate individual stakes
        stakes = [(total_stake / reciprocal_sum) / odd for odd in odds]
        
        return stakes
    
    @staticmethod
    def calculate_dutch_profit(total_stake: float, odds: List[float]) -> float:
        """Calculate guaranteed profit from dutching"""
        stakes = DutchingCalculator.calculate_dutch_stakes(total_stake, odds)
        
        # Profit is the same regardless of which selection wins
        profit = (stakes[0] * odds[0]) - total_stake
        
        return profit


class BankrollSimulator:
    """Simulate bankroll growth under various strategies"""
    
    @staticmethod
    def simulate_flat_betting(initial_bankroll: float, bet_size: float,
                             win_rate: float, odds: float, num_bets: int = 1000) -> Dict:
        """
        Simulate flat betting strategy
        
        Returns:
            Simulation results with statistics
        """
        bankroll_history = [initial_bankroll]
        current_bankroll = initial_bankroll
        wins = 0
        losses = 0
        
        for _ in range(num_bets):
            if current_bankroll < bet_size:
                break  # Bankroll depleted
            
            if np.random.random() < win_rate:
                current_bankroll += bet_size * (odds - 1)
                wins += 1
            else:
                current_bankroll -= bet_size
                losses += 1
            
            bankroll_history.append(current_bankroll)
        
        return {
            'final_bankroll': current_bankroll,
            'bankroll_history': bankroll_history,
            'total_bets': wins + losses,
            'wins': wins,
            'losses': losses,
            'win_rate_achieved': wins / (wins + losses) if (wins + losses) > 0 else 0,
            'roi': ((current_bankroll - initial_bankroll) / initial_bankroll) * 100
        }
    
    @staticmethod
    def simulate_percentage_betting(initial_bankroll: float, bet_percentage: float,
                                   win_rate: float, odds: float, num_bets: int = 1000) -> Dict:
        """
        Simulate percentage of bankroll betting strategy
        
        Args:
            bet_percentage: Percentage of current bankroll to bet (0-1)
        """
        bankroll_history = [initial_bankroll]
        current_bankroll = initial_bankroll
        wins = 0
        losses = 0
        
        for _ in range(num_bets):
            bet_size = current_bankroll * bet_percentage
            
            if np.random.random() < win_rate:
                current_bankroll += bet_size * (odds - 1)
                wins += 1
            else:
                current_bankroll -= bet_size
                losses += 1
            
            bankroll_history.append(current_bankroll)
        
        return {
            'final_bankroll': current_bankroll,
            'bankroll_history': bankroll_history,
            'total_bets': wins + losses,
            'wins': wins,
            'losses': losses,
            'win_rate_achieved': wins / (wins + losses) if (wins + losses) > 0 else 0,
            'roi': ((current_bankroll - initial_bankroll) / initial_bankroll) * 100
        }
    
    @staticmethod
    def compare_strategies(initial_bankroll: float, win_rate: float, 
                          odds: float, num_simulations: int = 100) -> Dict:
        """
        Compare different betting strategies through Monte Carlo simulation
        """
        strategies = {
            'flat_betting_conservative': [],
            'flat_betting_aggressive': [],
            'percentage_betting_2pct': [],
            'percentage_betting_5pct': [],
            'kelly_criterion': [],
            'half_kelly': []
        }
        
        for _ in range(num_simulations):
            # Flat betting - conservative (2% of initial)
            result = BankrollSimulator.simulate_flat_betting(
                initial_bankroll, initial_bankroll * 0.02, win_rate, odds, 500
            )
            strategies['flat_betting_conservative'].append(result['final_bankroll'])
            
            # Flat betting - aggressive (5% of initial)
            result = BankrollSimulator.simulate_flat_betting(
                initial_bankroll, initial_bankroll * 0.05, win_rate, odds, 500
            )
            strategies['flat_betting_aggressive'].append(result['final_bankroll'])
            
            # Percentage betting - 2%
            result = BankrollSimulator.simulate_percentage_betting(
                initial_bankroll, 0.02, win_rate, odds, 500
            )
            strategies['percentage_betting_2pct'].append(result['final_bankroll'])
            
            # Percentage betting - 5%
            result = BankrollSimulator.simulate_percentage_betting(
                initial_bankroll, 0.05, win_rate, odds, 500
            )
            strategies['percentage_betting_5pct'].append(result['final_bankroll'])
            
            # Kelly Criterion
            kelly_pct = KellyCriterionCalculator.calculate_kelly_stake(odds, win_rate, 1.0)
            if kelly_pct > 0:
                result = BankrollSimulator.simulate_percentage_betting(
                    initial_bankroll, kelly_pct, win_rate, odds, 500
                )
                strategies['kelly_criterion'].append(result['final_bankroll'])
            
            # Half Kelly
            half_kelly_pct = KellyCriterionCalculator.calculate_kelly_stake(odds, win_rate, 0.5)
            if half_kelly_pct > 0:
                result = BankrollSimulator.simulate_percentage_betting(
                    initial_bankroll, half_kelly_pct, win_rate, odds, 500
                )
                strategies['half_kelly'].append(result['final_bankroll'])
        
        # Calculate statistics for each strategy
        comparison = {}
        for strategy, results in strategies.items():
            if results:
                comparison[strategy] = {
                    'mean_final_bankroll': np.mean(results),
                    'median_final_bankroll': np.median(results),
                    'std_dev': np.std(results),
                    'min': np.min(results),
                    'max': np.max(results),
                    'bankruptcy_rate': sum(1 for r in results if r <= 0) / len(results) * 100
                }
        
        return comparison


def demonstrate_calculators():
    """Demonstrate all calculator features"""
    print("=" * 80)
    print("ADVANCED BETTING CALCULATOR DEMONSTRATION")
    print("=" * 80)
    
    # 1. Kelly Criterion
    print("\n1. KELLY CRITERION CALCULATOR")
    print("-" * 80)
    odds = 2.5
    win_prob = 0.45
    kelly_stake = KellyCriterionCalculator.calculate_kelly_stake(odds, win_prob, 1.0)
    half_kelly = KellyCriterionCalculator.calculate_kelly_stake(odds, win_prob, 0.5)
    
    print(f"Odds: {odds}")
    print(f"True Win Probability: {win_prob * 100}%")
    print(f"Full Kelly Stake: {kelly_stake * 100:.2f}% of bankroll")
    print(f"Half Kelly Stake: {half_kelly * 100:.2f}% of bankroll")
    print(f"\nWith $10,000 bankroll:")
    print(f"  Full Kelly: Bet ${10000 * kelly_stake:.2f}")
    print(f"  Half Kelly: Bet ${10000 * half_kelly:.2f}")
    
    # 2. Value Betting
    print("\n\n2. VALUE BETTING ANALYZER")
    print("-" * 80)
    bookmaker_odds = [
        {'outcome': 'Team A', 'bookmaker': 'BetMGM', 'odds': 2.10},
        {'outcome': 'Team A', 'bookmaker': 'DraftKings', 'odds': 2.05},
        {'outcome': 'Team B', 'bookmaker': 'FanDuel', 'odds': 1.95},
    ]
    true_probs = {'Team A': 0.55, 'Team B': 0.45}
    
    value_bets = ValueBettingAnalyzer.find_value_bets(bookmaker_odds, true_probs, 0.03)
    
    if value_bets:
        print("Value bets found:")
        for vb in value_bets:
            print(f"\n  {vb['outcome']} @ {vb['odds']} on {vb['bookmaker']}")
            print(f"  Expected Value: +{vb['ev_percentage']:.2f}%")
            print(f"  True Probability: {vb['true_probability']*100:.1f}%")
    else:
        print("No value bets found.")
    
    # 3. Hedging
    print("\n\n3. HEDGING CALCULATOR")
    print("-" * 80)
    initial_bet = {'stake': 100, 'odds': 5.0, 'outcome': 'Team A Wins'}
    hedge_odds = 1.5
    
    hedge_calc = HedgingCalculator.calculate_hedge_bet(initial_bet, hedge_odds)
    
    print(f"Initial Bet: ${initial_bet['stake']} at {initial_bet['odds']}")
    print(f"Hedge Odds Available: {hedge_odds}")
    print(f"\nHedge Strategy:")
    print(f"  Bet ${hedge_calc['hedge_stake']:.2f} on opposing outcome")
    print(f"  Profit if initial bet wins: ${hedge_calc['profit_if_initial_wins']:.2f}")
    print(f"  Profit if hedge bet wins: ${hedge_calc['profit_if_hedge_wins']:.2f}")
    print(f"  Guaranteed Profit: ${hedge_calc['guaranteed_profit']:.2f}")
    
    # 4. Free Bet Conversion
    print("\n\n4. FREE BET CONVERSION (MATCHED BETTING)")
    print("-" * 80)
    freebet = 50
    back_odds = 3.0
    lay_odds = 3.1
    
    conversion = HedgingCalculator.calculate_freebet_conversion(freebet, back_odds, lay_odds)
    
    print(f"Free Bet: ${freebet}")
    print(f"Back Odds: {back_odds} | Lay Odds: {lay_odds}")
    print(f"\nConversion Strategy:")
    print(f"  Lay Stake: ${conversion['lay_stake']:.2f}")
    print(f"  Lay Liability: ${conversion['lay_liability']:.2f}")
    print(f"  Guaranteed Profit: ${conversion['guaranteed_profit']:.2f}")
    print(f"  Conversion Rate: {conversion['conversion_rate']:.2f}%")
    
    # 5. Dutching
    print("\n\n5. DUTCHING CALCULATOR")
    print("-" * 80)
    total_stake = 100
    dutch_odds = [3.0, 4.5, 6.0]
    
    stakes = DutchingCalculator.calculate_dutch_stakes(total_stake, dutch_odds)
    profit = DutchingCalculator.calculate_dutch_profit(total_stake, dutch_odds)
    
    print(f"Total Stake: ${total_stake}")
    print(f"Odds: {dutch_odds}")
    print(f"\nStakes:")
    for i, (stake, odd) in enumerate(zip(stakes, dutch_odds), 1):
        print(f"  Selection {i} ({odd}): ${stake:.2f}")
    print(f"\nGuaranteed Profit: ${profit:.2f}")
    
    # 6. Strategy Comparison
    print("\n\n6. BETTING STRATEGY COMPARISON (100 simulations)")
    print("-" * 80)
    comparison = BankrollSimulator.compare_strategies(
        initial_bankroll=10000,
        win_rate=0.53,
        odds=2.0,
        num_simulations=100
    )
    
    print(f"Initial Bankroll: $10,000")
    print(f"Win Rate: 53% | Odds: 2.0")
    print(f"\nResults after 500 bets:")
    print(f"\n{'Strategy':<30} {'Mean Final':<15} {'Bankruptcy %':<15}")
    print("-" * 80)
    
    for strategy, stats in comparison.items():
        print(f"{strategy:<30} ${stats['mean_final_bankroll']:<14,.2f} {stats['bankruptcy_rate']:<14.1f}%")


if __name__ == "__main__":
    demonstrate_calculators()
    
    # Save sample calculations to file
    print("\n\n" + "=" * 80)
    print("Saving detailed calculations to 'betting_calculations.json'...")
    
    results = {
        'kelly_criterion': {
            'odds': 2.5,
            'win_probability': 0.45,
            'full_kelly_percentage': KellyCriterionCalculator.calculate_kelly_stake(2.5, 0.45, 1.0) * 100,
            'half_kelly_percentage': KellyCriterionCalculator.calculate_kelly_stake(2.5, 0.45, 0.5) * 100
        },
        'value_betting_example': ValueBettingAnalyzer.find_value_bets(
            [{'outcome': 'Team A', 'bookmaker': 'BetMGM', 'odds': 2.10}],
            {'Team A': 0.55},
            0.03
        ),
        'hedging_example': HedgingCalculator.calculate_hedge_bet(
            {'stake': 100, 'odds': 5.0, 'outcome': 'Team A'},
            1.5
        ),
        'freebet_conversion': HedgingCalculator.calculate_freebet_conversion(50, 3.0, 3.1)
    }
    
    with open('betting_calculations.json', 'w') as f:
        json.dumps(results, f, indent=2)
    
    print("✅ Complete! Check 'betting_calculations.json' for detailed results.")
