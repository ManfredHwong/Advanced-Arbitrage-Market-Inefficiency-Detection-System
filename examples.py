"""
Example Usage Scripts
Demonstrates various features of the Sports Arbitrage Finder
"""

from sports_arbitrage_finder import (
    AdvancedArbitrageFinder, 
    BankrollSettings,
    NotificationManager,
    ArbitrageOpportunity
)
from betting_calculator import (
    KellyCriterionCalculator,
    ValueBettingAnalyzer,
    HedgingCalculator,
    BankrollSimulator
)
import json
from datetime import datetime


def example_1_basic_scan():
    """Example 1: Basic arbitrage scan"""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Basic Arbitrage Scan")
    print("=" * 80)
    
    # Initialize with minimal config
    config = {
        'bankroll': {
            'total_bankroll': 5000.0,
            'max_stake_percentage': 3.0,
            'min_profit_threshold': 0.5
        }
    }
    
    finder = AdvancedArbitrageFinder(api_key=None, config=config)
    
    # Fetch odds (using sample data since no API key)
    events = finder.fetch_odds(sport='upcoming')
    print(f"Fetched {len(events)} events")
    
    # Find opportunities
    opportunities = finder.find_all_opportunities(events)
    print(f"Found {len(opportunities)} arbitrage opportunities")
    
    # Display first opportunity if found
    if opportunities:
        opp = opportunities[0]
        print(f"\nBest Opportunity:")
        print(f"  Event: {opp.event_name}")
        print(f"  Profit: {opp.profit_percentage:.2f}%")
        print(f"  Market: {opp.market_type}")
        print(f"  Risk Score: {opp.risk_score:.1f}/10")


def example_2_live_monitoring():
    """Example 2: Live monitoring with notifications"""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Live Monitoring Setup")
    print("=" * 80)
    
    # Configure with notifications
    config = {
        'notifications': {
            'enabled': ['console'],  # Add 'telegram' or 'email' as needed
        },
        'bankroll': {
            'total_bankroll': 10000.0,
            'max_stake_percentage': 5.0,
            'min_profit_threshold': 1.0
        }
    }
    
    finder = AdvancedArbitrageFinder(api_key=None, config=config)
    
    # Start monitoring (would run continuously in real use)
    print("Starting live monitoring...")
    print("In real usage, this would run continuously.")
    print("Example code:")
    print("  finder.start_live_monitoring(sports=['basketball_nba'], interval=60)")
    print("  # Monitors NBA games, checks every 60 seconds")


def example_3_kelly_criterion():
    """Example 3: Kelly Criterion stake sizing"""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Kelly Criterion Stake Sizing")
    print("=" * 80)
    
    # Scenario: You estimate 55% chance of Team A winning
    # Bookmaker offers 2.0 odds (50% implied probability)
    
    win_probability = 0.55
    odds = 2.0
    bankroll = 10000.0
    
    # Calculate Kelly stake
    full_kelly = KellyCriterionCalculator.calculate_kelly_stake(odds, win_probability, 1.0)
    half_kelly = KellyCriterionCalculator.calculate_kelly_stake(odds, win_probability, 0.5)
    quarter_kelly = KellyCriterionCalculator.calculate_kelly_stake(odds, win_probability, 0.25)
    
    print(f"Scenario:")
    print(f"  Your estimate: {win_probability*100}% chance of winning")
    print(f"  Bookmaker odds: {odds} (implied {(1/odds)*100:.1f}%)")
    print(f"  Your edge: {(win_probability - 1/odds)*100:.1f}%")
    print(f"\nRecommended stakes for ${bankroll:,.0f} bankroll:")
    print(f"  Full Kelly:    {full_kelly*100:6.2f}% = ${bankroll*full_kelly:8,.2f}")
    print(f"  Half Kelly:    {half_kelly*100:6.2f}% = ${bankroll*half_kelly:8,.2f}")
    print(f"  Quarter Kelly: {quarter_kelly*100:6.2f}% = ${bankroll*quarter_kelly:8,.2f}")
    print(f"\n💡 Tip: Most professionals use 1/4 to 1/2 Kelly for reduced variance")


def example_4_value_betting():
    """Example 4: Finding value bets"""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Value Betting Analysis")
    print("=" * 80)
    
    # Available odds from different bookmakers
    bookmaker_odds = [
        {'outcome': 'Lakers Win', 'bookmaker': 'DraftKings', 'odds': 2.10},
        {'outcome': 'Lakers Win', 'bookmaker': 'FanDuel', 'odds': 2.05},
        {'outcome': 'Lakers Win', 'bookmaker': 'BetMGM', 'odds': 2.15},
        {'outcome': 'Warriors Win', 'bookmaker': 'DraftKings', 'odds': 1.80},
        {'outcome': 'Warriors Win', 'bookmaker': 'FanDuel', 'odds': 1.85},
    ]
    
    # Your estimated true probabilities
    true_probabilities = {
        'Lakers Win': 0.52,  # You think Lakers have 52% chance
        'Warriors Win': 0.48
    }
    
    # Find value bets
    value_bets = ValueBettingAnalyzer.find_value_bets(
        bookmaker_odds, 
        true_probabilities, 
        min_ev_threshold=0.03
    )
    
    print("Your probability estimates:")
    for outcome, prob in true_probabilities.items():
        print(f"  {outcome}: {prob*100:.1f}%")
    
    print(f"\nValue bets found (minimum 3% EV):")
    if value_bets:
        for vb in value_bets:
            print(f"\n  ✅ {vb['outcome']} @ {vb['odds']} on {vb['bookmaker']}")
            print(f"     Expected Value: +{vb['ev_percentage']:.2f}%")
            print(f"     Bookmaker implies: {(1/vb['odds'])*100:.1f}%")
            print(f"     Your estimate: {vb['true_probability']*100:.1f}%")
    else:
        print("  No value bets found with current criteria")


def example_5_hedging():
    """Example 5: Hedge betting"""
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Hedging Strategy")
    print("=" * 80)
    
    # Scenario: You bet on a team to win championship at start of season
    initial_bet = {
        'stake': 100,
        'odds': 10.0,
        'outcome': 'Lakers to win championship'
    }
    
    # Team made it to finals, now you can hedge
    hedge_odds = 1.50  # Opponent in finals
    
    print("Scenario:")
    print(f"  Initial bet: ${initial_bet['stake']} on {initial_bet['outcome']}")
    print(f"  Initial odds: {initial_bet['odds']}")
    print(f"  Potential return if wins: ${initial_bet['stake'] * initial_bet['odds']}")
    print(f"\n  Team made finals! Hedge odds available: {hedge_odds}")
    
    # Calculate hedge
    hedge_info = HedgingCalculator.calculate_hedge_bet(initial_bet, hedge_odds)
    
    print(f"\nHedging Strategy:")
    print(f"  Bet ${hedge_info['hedge_stake']:.2f} on opponent at {hedge_odds}")
    print(f"\nOutcomes:")
    print(f"  If Lakers win:   Profit = ${hedge_info['profit_if_initial_wins']:.2f}")
    print(f"  If opponent wins: Profit = ${hedge_info['profit_if_hedge_wins']:.2f}")
    print(f"  Guaranteed profit: ${hedge_info['guaranteed_profit']:.2f}")
    print(f"  Total invested: ${hedge_info['total_staked']:.2f}")
    print(f"  ROI: {(hedge_info['guaranteed_profit']/hedge_info['total_staked'])*100:.1f}%")


def example_6_freebet_conversion():
    """Example 6: Free bet conversion (matched betting)"""
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Free Bet Conversion")
    print("=" * 80)
    
    # Scenario: Received a $50 free bet from a promotion
    freebet_amount = 50
    back_odds = 3.5  # Odds at bookmaker (using free bet)
    lay_odds = 3.6   # Lay odds at betting exchange
    commission = 0.02  # 2% exchange commission
    
    print("Scenario:")
    print(f"  Free bet value: ${freebet_amount}")
    print(f"  Back odds (bookmaker): {back_odds}")
    print(f"  Lay odds (exchange): {lay_odds}")
    print(f"  Exchange commission: {commission*100}%")
    
    conversion = HedgingCalculator.calculate_freebet_conversion(
        freebet_amount, back_odds, lay_odds, commission
    )
    
    print(f"\nOptimal Conversion Strategy:")
    print(f"  1. Use ${freebet_amount} free bet at bookmaker @ {back_odds}")
    print(f"  2. Lay ${conversion['lay_stake']:.2f} at exchange @ {lay_odds}")
    print(f"\nOutcomes:")
    print(f"  If back bet wins:  Profit = ${conversion['if_back_wins']:.2f}")
    print(f"  If lay bet wins:   Profit = ${conversion['if_lay_wins']:.2f}")
    print(f"  Guaranteed profit: ${conversion['guaranteed_profit']:.2f}")
    print(f"  Conversion rate:   {conversion['conversion_rate']:.1f}%")
    print(f"\n💡 Tip: 75-85% conversion rate is typical for free bets")


def example_7_bankroll_simulation():
    """Example 7: Bankroll growth simulation"""
    print("\n" + "=" * 80)
    print("EXAMPLE 7: Bankroll Simulation - Strategy Comparison")
    print("=" * 80)
    
    initial_bankroll = 10000
    win_rate = 0.53  # 53% win rate
    odds = 2.0       # Even money bets
    
    print(f"Simulation Parameters:")
    print(f"  Starting bankroll: ${initial_bankroll:,}")
    print(f"  Win rate: {win_rate*100}%")
    print(f"  Average odds: {odds}")
    print(f"  Number of bets: 500")
    print(f"  Simulations per strategy: 100")
    
    print(f"\nRunning simulations...")
    comparison = BankrollSimulator.compare_strategies(
        initial_bankroll, win_rate, odds, num_simulations=100
    )
    
    print(f"\nResults (after 500 bets, averaged over 100 simulations):")
    print(f"\n{'Strategy':<30} {'Mean Final':<15} {'Median':<15} {'Bankruptcy %':<15}")
    print("=" * 80)
    
    for strategy, stats in sorted(comparison.items(), 
                                  key=lambda x: x[1]['mean_final_bankroll'], 
                                  reverse=True):
        print(f"{strategy:<30} ${stats['mean_final_bankroll']:<14,.0f} "
              f"${stats['median_final_bankroll']:<14,.0f} "
              f"{stats['bankruptcy_rate']:<14.1f}%")
    
    print(f"\n💡 Insights:")
    print(f"   • Kelly Criterion maximizes growth but has higher variance")
    print(f"   • Half Kelly offers good balance of growth and safety")
    print(f"   • Flat betting is most conservative but slower growth")


def example_8_complete_workflow():
    """Example 8: Complete arbitrage workflow"""
    print("\n" + "=" * 80)
    print("EXAMPLE 8: Complete Arbitrage Workflow")
    print("=" * 80)
    
    # 1. Initialize finder
    config = {
        'bankroll': {
            'total_bankroll': 10000.0,
            'max_stake_percentage': 5.0,
            'min_profit_threshold': 0.5
        }
    }
    
    finder = AdvancedArbitrageFinder(api_key=None, config=config)
    
    # 2. Scan for opportunities
    print("\n1. Scanning for opportunities...")
    events = finder.fetch_odds(sport='upcoming')
    opportunities = finder.find_all_opportunities(events)
    
    if not opportunities:
        print("   No opportunities found")
        return
    
    print(f"   Found {len(opportunities)} opportunities")
    
    # 3. Select best opportunity
    best_opp = max(opportunities, key=lambda x: x.profit_percentage)
    print(f"\n2. Best opportunity:")
    print(f"   Event: {best_opp.event_name}")
    print(f"   Profit: {best_opp.profit_percentage:.2f}%")
    print(f"   Risk Score: {best_opp.risk_score:.1f}/10")
    
    # 4. Calculate stakes
    print(f"\n3. Calculating optimal stakes...")
    stakes_info = finder.calculate_optimal_stakes(best_opp)
    
    print(f"   Recommended stakes:")
    for outcome, stake_data in stakes_info['stakes'].items():
        print(f"   • {outcome}")
        print(f"     Bookmaker: {stake_data['bookmaker']}")
        print(f"     Odds: {stake_data['odds']}")
        print(f"     Stake: ${stake_data['stake']}")
        print(f"     Potential return: ${stake_data['potential_return']}")
    
    print(f"\n4. Summary:")
    print(f"   Total stake: ${stakes_info['total_stake']}")
    print(f"   Guaranteed profit: ${stakes_info['guaranteed_profit']}")
    print(f"   ROI: {stakes_info['roi']}%")
    
    # 5. Save to database
    print(f"\n5. Saving to database...")
    opp_id = finder.db.save_opportunity(best_opp)
    print(f"   Saved as opportunity #{opp_id}")
    
    # 6. Generate report
    print(f"\n6. Generating report...")
    report = finder.generate_report([best_opp])
    
    with open('example_opportunity_report.txt', 'w') as f:
        f.write(report)
    
    print(f"   Report saved to 'example_opportunity_report.txt'")
    
    print(f"\n✅ Workflow complete!")


def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("SPORTS ARBITRAGE FINDER - EXAMPLE USAGE")
    print("=" * 80)
    print("\nThis script demonstrates various features of the arbitrage finder.")
    print("Each example is independent and can be run separately.\n")
    
    examples = [
        ("Basic Arbitrage Scan", example_1_basic_scan),
        ("Live Monitoring Setup", example_2_live_monitoring),
        ("Kelly Criterion", example_3_kelly_criterion),
        ("Value Betting", example_4_value_betting),
        ("Hedging Strategy", example_5_hedging),
        ("Free Bet Conversion", example_6_freebet_conversion),
        ("Bankroll Simulation", example_7_bankroll_simulation),
        ("Complete Workflow", example_8_complete_workflow),
    ]
    
    print("Available examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    print(f"  {len(examples)+1}. Run all examples")
    print(f"  0. Exit")
    
    choice = input("\nSelect example to run (0-9): ").strip()
    
    if choice == '0':
        return
    elif choice == str(len(examples)+1):
        for name, func in examples:
            func()
            input("\nPress Enter to continue to next example...")
    elif choice.isdigit() and 1 <= int(choice) <= len(examples):
        examples[int(choice)-1][1]()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
