#!/usr/bin/env python3
"""
Quick Start Script for Sports Arbitrage Finder
Helps users get started quickly with minimal configuration
"""

import os
import sys
import json
from sports_arbitrage_finder import AdvancedArbitrageFinder


def print_banner():
    """Print welcome banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║        SPORTS BETTING ARBITRAGE FINDER - QUICK START          ║
    ║                                                               ║
    ║              Find Guaranteed Profit Opportunities             ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def interactive_setup():
    """Interactive setup for first-time users"""
    print("\n🎯 First Time Setup\n")
    print("This wizard will help you configure the arbitrage finder.\n")
    
    config = {}
    
    # API Key
    print("=" * 70)
    print("1. API KEY SETUP")
    print("=" * 70)
    print("To use live data, you need an API key from The Odds API.")
    print("Visit: https://the-odds-api.com")
    print("Free tier: 500 requests/month")
    print("\nPress Enter to skip and use sample data for testing.")
    
    api_key = input("\nEnter your API key (or press Enter to skip): ").strip()
    
    # Bankroll
    print("\n" + "=" * 70)
    print("2. BANKROLL MANAGEMENT")
    print("=" * 70)
    
    bankroll = input("Enter your total bankroll (default: $1000): ").strip()
    bankroll = float(bankroll) if bankroll else 1000.0
    
    max_stake = input("Max stake % per opportunity (default: 5%): ").strip()
    max_stake = float(max_stake) if max_stake else 5.0
    
    min_profit = input("Minimum profit threshold % (default: 0.5%): ").strip()
    min_profit = float(min_profit) if min_profit else 0.5
    
    # Notifications
    print("\n" + "=" * 70)
    print("3. NOTIFICATIONS")
    print("=" * 70)
    print("How would you like to be notified?")
    print("1. Console only (default)")
    print("2. Console + Email")
    print("3. Console + Telegram")
    print("4. All notifications")
    
    notif_choice = input("\nChoose (1-4, default: 1): ").strip()
    
    notifications = {'enabled': ['console']}
    
    if notif_choice in ['2', '4']:
        print("\n📧 Email Setup:")
        email = input("  Your email: ").strip()
        password = input("  App password: ").strip()
        smtp = input("  SMTP server (default: smtp.gmail.com): ").strip() or "smtp.gmail.com"
        
        notifications['email'] = {
            'smtp_server': smtp,
            'smtp_port': 587,
            'from_email': email,
            'to_email': email,
            'username': email,
            'password': password
        }
        notifications['enabled'].append('email')
    
    if notif_choice in ['3', '4']:
        print("\n📱 Telegram Setup:")
        print("  1. Message @BotFather on Telegram to create a bot")
        print("  2. Message @userinfobot to get your chat ID")
        bot_token = input("  Bot token: ").strip()
        chat_id = input("  Chat ID: ").strip()
        
        notifications['telegram'] = {
            'bot_token': bot_token,
            'chat_id': chat_id
        }
        notifications['enabled'].append('telegram')
    
    # Build config
    config = {
        'notifications': notifications,
        'bankroll': {
            'total_bankroll': bankroll,
            'max_stake_percentage': max_stake,
            'min_profit_threshold': min_profit,
            'kelly_criterion': False,
            'conservative_kelly': 0.25
        }
    }
    
    # Save config
    with open('user_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("\n✅ Configuration saved to 'user_config.json'")
    
    return api_key, config


def load_config():
    """Load existing configuration"""
    if os.path.exists('user_config.json'):
        with open('user_config.json', 'r') as f:
            return json.load(f)
    return None


def quick_scan():
    """Perform a quick scan for opportunities"""
    print("\n🔍 Scanning for arbitrage opportunities...")
    print("This may take a few moments...\n")
    
    # Check for existing config
    config = load_config()
    api_key = None
    
    if config is None:
        print("No configuration found. Let's set up!")
        api_key, config = interactive_setup()
    else:
        print("✅ Using saved configuration from 'user_config.json'")
        use_api = input("\nDo you have an API key to use? (y/n, default: n): ").strip().lower()
        if use_api == 'y':
            api_key = input("Enter your API key: ").strip()
    
    # Initialize finder
    finder = AdvancedArbitrageFinder(api_key=api_key, config=config)
    
    # Fetch and analyze
    print("\n" + "=" * 70)
    print("Fetching latest odds...")
    events = finder.fetch_odds(sport='upcoming')
    
    print(f"Analyzing {len(events)} events across all markets...")
    opportunities = finder.find_all_opportunities(events)
    
    if opportunities:
        print(f"\n✅ Found {len(opportunities)} arbitrage opportunities!\n")
        
        # Generate and display report
        report = finder.generate_report(opportunities)
        print(report)
        
        # Save report
        filename = 'arbitrage_report.txt'
        with open(filename, 'w') as f:
            f.write(report)
        print(f"\n📄 Full report saved to '{filename}'")
        
        # Ask about CSV export
        export = input("\nExport to CSV? (y/n): ").strip().lower()
        if export == 'y':
            csv_filename = 'opportunities.csv'
            finder.export_opportunities_csv(opportunities, csv_filename)
            print(f"✅ Exported to '{csv_filename}'")
    else:
        print("\n❌ No arbitrage opportunities found at this time.")
        print("\nTips:")
        print("  • Try again later (odds change frequently)")
        print("  • Lower your minimum profit threshold")
        print("  • Check more sports/markets")
    
    return finder, opportunities


def start_monitoring(finder):
    """Start live monitoring mode"""
    print("\n" + "=" * 70)
    print("LIVE MONITORING MODE")
    print("=" * 70)
    
    interval = input("\nMonitoring interval in seconds (default: 60): ").strip()
    interval = int(interval) if interval.isdigit() else 60
    
    print(f"\n▶️  Starting live monitoring (checking every {interval}s)")
    print("Press Ctrl+C to stop...\n")
    
    finder.start_live_monitoring(sports=['upcoming'], interval=interval)
    
    try:
        # Keep running
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏸️  Stopping monitoring...")
        finder.stop_live_monitoring()
        print("✅ Monitoring stopped")


def show_statistics(finder):
    """Display historical statistics"""
    print("\n" + "=" * 70)
    print("PERFORMANCE STATISTICS")
    print("=" * 70)
    
    days = input("\nShow stats for last N days (default: 30): ").strip()
    days = int(days) if days.isdigit() else 30
    
    stats = finder.db.get_statistics(days=days)
    
    print(f"\nStatistics for the last {days} days:")
    print("-" * 70)
    print(f"Total Opportunities Found: {stats['total_opportunities']}")
    
    if stats['avg_profit']:
        print(f"Average Profit: {stats['avg_profit']:.2f}%")
        print(f"Best Opportunity: {stats['max_profit']:.2f}%")
        print(f"Worst Opportunity: {stats['min_profit']:.2f}%")
    else:
        print("No historical data available yet.")


def main():
    """Main entry point"""
    print_banner()
    
    finder = None
    opportunities = None
    
    while True:
        print("\n" + "=" * 70)
        print("MAIN MENU")
        print("=" * 70)
        print("1. Quick Scan (recommended for first-time users)")
        print("2. Start Live Monitoring")
        print("3. View Statistics")
        print("4. Run Setup Wizard")
        print("5. Advanced Calculators Demo")
        print("6. Launch Web Dashboard")
        print("7. Exit")
        print("=" * 70)
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            finder, opportunities = quick_scan()
        
        elif choice == '2':
            if finder is None:
                print("\nInitializing finder...")
                config = load_config()
                if config is None:
                    print("Running setup first...")
                    api_key, config = interactive_setup()
                else:
                    api_key = None
                finder = AdvancedArbitrageFinder(api_key=api_key, config=config)
            
            start_monitoring(finder)
        
        elif choice == '3':
            if finder is None:
                config = load_config() or {}
                finder = AdvancedArbitrageFinder(config=config)
            
            show_statistics(finder)
        
        elif choice == '4':
            interactive_setup()
        
        elif choice == '5':
            print("\n🧮 Launching betting calculators...")
            import betting_calculator
            betting_calculator.demonstrate_calculators()
            input("\nPress Enter to continue...")
        
        elif choice == '6':
            print("\n🌐 Starting web dashboard...")
            print("The dashboard will open at http://localhost:5000")
            print("\nNote: This will block the terminal. Press Ctrl+C to stop.")
            print("You may want to run this in a separate terminal instead:")
            print("  python web_dashboard.py\n")
            
            proceed = input("Continue? (y/n): ").strip().lower()
            if proceed == 'y':
                import web_dashboard
                web_dashboard.initialize_app()
                web_dashboard.socketio.run(web_dashboard.app, debug=False, 
                                          host='0.0.0.0', port=5000)
        
        elif choice == '7':
            if finder and finder.is_monitoring:
                finder.stop_live_monitoring()
            print("\n👋 Thank you for using Sports Arbitrage Finder!")
            print("Good luck with your betting! 🍀\n")
            break
        
        else:
            print("\n❌ Invalid option. Please choose 1-7.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted by user")
        print("Exiting...\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("\nPlease check your configuration and try again.")
        sys.exit(1)
