"""
Web Dashboard for Sports Arbitrage Finder
Real-time visualization and monitoring interface
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import json
from datetime import datetime, timedelta
from sports_arbitrage_finder import AdvancedArbitrageFinder
import threading
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global finder instance
finder = None
monitoring_thread = None
is_monitoring = False

# Configuration
CONFIG = {
    'notifications': {
        'enabled': ['console']
    },
    'bankroll': {
        'total_bankroll': 10000.0,
        'max_stake_percentage': 5.0,
        'min_profit_threshold': 0.5
    }
}


def background_monitoring():
    """Background thread for monitoring arbitrage opportunities"""
    global is_monitoring
    
    while is_monitoring:
        try:
            events = finder.fetch_odds(sport='upcoming')
            opportunities = finder.find_all_opportunities(events)
            
            if opportunities:
                # Send opportunities to connected clients
                socketio.emit('new_opportunities', {
                    'opportunities': [opp.to_dict() for opp in opportunities],
                    'timestamp': datetime.now().isoformat()
                })
            
            time.sleep(60)  # Check every minute
        except Exception as e:
            print(f"Error in monitoring: {e}")
            time.sleep(60)


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/scan', methods=['POST'])
def scan_opportunities():
    """API endpoint to scan for opportunities"""
    try:
        data = request.get_json()
        sport = data.get('sport', 'upcoming')
        
        events = finder.fetch_odds(sport=sport)
        opportunities = finder.find_all_opportunities(events)
        
        return jsonify({
            'success': True,
            'count': len(opportunities),
            'opportunities': [opp.to_dict() for opp in opportunities]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get statistics from database"""
    try:
        days = int(request.args.get('days', 30))
        stats = finder.db.get_statistics(days=days)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/monitoring/start', methods=['POST'])
def start_monitoring():
    """Start live monitoring"""
    global monitoring_thread, is_monitoring
    
    if is_monitoring:
        return jsonify({
            'success': False,
            'message': 'Monitoring already running'
        })
    
    is_monitoring = True
    monitoring_thread = threading.Thread(target=background_monitoring, daemon=True)
    monitoring_thread.start()
    
    return jsonify({
        'success': True,
        'message': 'Monitoring started'
    })


@app.route('/api/monitoring/stop', methods=['POST'])
def stop_monitoring():
    """Stop live monitoring"""
    global is_monitoring
    
    is_monitoring = False
    
    return jsonify({
        'success': True,
        'message': 'Monitoring stopped'
    })


@app.route('/api/config', methods=['GET', 'POST'])
def manage_config():
    """Get or update configuration"""
    global CONFIG, finder
    
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'config': CONFIG
        })
    
    elif request.method == 'POST':
        try:
            new_config = request.get_json()
            CONFIG.update(new_config)
            
            # Reinitialize finder with new config
            finder = AdvancedArbitrageFinder(config=CONFIG)
            
            return jsonify({
                'success': True,
                'message': 'Configuration updated'
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('status', {'message': 'Connected to arbitrage finder'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')


def create_html_template():
    """Create the dashboard HTML template"""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sports Arbitrage Dashboard</title>
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        
        h1 {
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .controls {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 20px;
        }
        
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        
        button:hover {
            background: #5568d3;
        }
        
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        
        .status {
            display: inline-block;
            padding: 8px 16px;
            background: #f0f0f0;
            border-radius: 20px;
            font-size: 14px;
            margin-left: 10px;
        }
        
        .status.active {
            background: #4caf50;
            color: white;
        }
        
        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .card h2 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .stat-value {
            font-size: 2.5em;
            font-weight: bold;
            color: #764ba2;
        }
        
        .stat-label {
            color: #666;
            font-size: 0.9em;
            margin-top: 5px;
        }
        
        .opportunities {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .opportunity {
            border: 2px solid #f0f0f0;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            transition: all 0.3s;
        }
        
        .opportunity:hover {
            border-color: #667eea;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
        }
        
        .opportunity-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .event-name {
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
        }
        
        .profit-badge {
            background: #4caf50;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 1.1em;
        }
        
        .bets {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .bet {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }
        
        .bet-outcome {
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }
        
        .bet-details {
            font-size: 0.9em;
            color: #666;
        }
        
        .risk-score {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.85em;
            font-weight: bold;
        }
        
        .risk-low {
            background: #d4edda;
            color: #155724;
        }
        
        .risk-medium {
            background: #fff3cd;
            color: #856404;
        }
        
        .risk-high {
            background: #f8d7da;
            color: #721c24;
        }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #999;
        }
        
        .empty-state i {
            font-size: 4em;
            margin-bottom: 20px;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎯 Sports Arbitrage Dashboard</h1>
            <p>Real-time arbitrage opportunity detection and monitoring</p>
            
            <div class="controls">
                <button onclick="scanOpportunities()">🔍 Scan Now</button>
                <button onclick="toggleMonitoring()" id="monitorBtn">▶️ Start Monitoring</button>
                <button onclick="loadStatistics()">📊 View Stats</button>
                <span class="status" id="status">Idle</span>
            </div>
        </header>
        
        <div class="dashboard">
            <div class="card">
                <h2>Opportunities Found</h2>
                <div class="stat-value" id="totalOpps">0</div>
                <div class="stat-label">In last scan</div>
            </div>
            
            <div class="card">
                <h2>Best Profit</h2>
                <div class="stat-value" id="bestProfit">0%</div>
                <div class="stat-label">Highest opportunity</div>
            </div>
            
            <div class="card">
                <h2>Average Profit</h2>
                <div class="stat-value" id="avgProfit">0%</div>
                <div class="stat-label">Across all opportunities</div>
            </div>
            
            <div class="card">
                <h2>Monitoring Status</h2>
                <div class="stat-value" id="monitorStatus">⏸️</div>
                <div class="stat-label">Live monitoring</div>
            </div>
        </div>
        
        <div class="opportunities">
            <h2>Current Opportunities</h2>
            <div id="opportunitiesList">
                <div class="empty-state">
                    <div style="font-size: 4em; margin-bottom: 20px;">🔍</div>
                    <p>No opportunities found yet. Click "Scan Now" to search for arbitrage.</p>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        const socket = io();
        let isMonitoring = false;
        
        socket.on('connect', () => {
            console.log('Connected to server');
        });
        
        socket.on('new_opportunities', (data) => {
            console.log('New opportunities received:', data);
            displayOpportunities(data.opportunities);
        });
        
        socket.on('status', (data) => {
            console.log('Status:', data.message);
        });
        
        async function scanOpportunities() {
            const statusEl = document.getElementById('status');
            const listEl = document.getElementById('opportunitiesList');
            
            statusEl.textContent = 'Scanning...';
            listEl.innerHTML = '<div class="spinner"></div>';
            
            try {
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ sport: 'upcoming' })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    displayOpportunities(data.opportunities);
                    statusEl.textContent = `Found ${data.count} opportunities`;
                } else {
                    statusEl.textContent = 'Scan failed';
                    listEl.innerHTML = '<div class="empty-state"><p>Error: ' + data.error + '</p></div>';
                }
            } catch (error) {
                console.error('Error:', error);
                statusEl.textContent = 'Error occurred';
            }
        }
        
        function displayOpportunities(opportunities) {
            const listEl = document.getElementById('opportunitiesList');
            const totalOppsEl = document.getElementById('totalOpps');
            const bestProfitEl = document.getElementById('bestProfit');
            const avgProfitEl = document.getElementById('avgProfit');
            
            if (!opportunities || opportunities.length === 0) {
                listEl.innerHTML = '<div class="empty-state"><div style="font-size: 4em; margin-bottom: 20px;">😔</div><p>No arbitrage opportunities found.</p></div>';
                return;
            }
            
            // Update stats
            totalOppsEl.textContent = opportunities.length;
            const profits = opportunities.map(o => o.profit_percentage);
            bestProfitEl.textContent = Math.max(...profits).toFixed(2) + '%';
            avgProfitEl.textContent = (profits.reduce((a, b) => a + b, 0) / profits.length).toFixed(2) + '%';
            
            // Display opportunities
            listEl.innerHTML = opportunities.map(opp => {
                const riskClass = opp.risk_score < 3 ? 'risk-low' : opp.risk_score < 6 ? 'risk-medium' : 'risk-high';
                const riskLabel = opp.risk_score < 3 ? 'Low Risk' : opp.risk_score < 6 ? 'Medium Risk' : 'High Risk';
                
                return `
                    <div class="opportunity">
                        <div class="opportunity-header">
                            <div>
                                <div class="event-name">${opp.event_name}</div>
                                <div style="color: #666; font-size: 0.9em; margin-top: 5px;">
                                    ${opp.sport} • ${opp.market_type} • ${new Date(opp.commence_time).toLocaleString()}
                                </div>
                            </div>
                            <div style="text-align: right;">
                                <div class="profit-badge">+${opp.profit_percentage.toFixed(2)}%</div>
                                <div style="margin-top: 8px;">
                                    <span class="risk-score ${riskClass}">${riskLabel}</span>
                                </div>
                            </div>
                        </div>
                        
                        <div class="bets">
                            ${opp.bets.map(bet => `
                                <div class="bet">
                                    <div class="bet-outcome">${bet.outcome}</div>
                                    <div class="bet-details">
                                        📊 Odds: ${bet.odds.toFixed(2)}<br>
                                        🏢 ${bet.bookmaker}<br>
                                        💰 Stake: ${bet.stake_percentage.toFixed(2)}%
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                `;
            }).join('');
        }
        
        async function toggleMonitoring() {
            const btn = document.getElementById('monitorBtn');
            const statusEl = document.getElementById('monitorStatus');
            
            const endpoint = isMonitoring ? '/api/monitoring/stop' : '/api/monitoring/start';
            
            try {
                const response = await fetch(endpoint, { method: 'POST' });
                const data = await response.json();
                
                if (data.success) {
                    isMonitoring = !isMonitoring;
                    btn.textContent = isMonitoring ? '⏸️ Stop Monitoring' : '▶️ Start Monitoring';
                    statusEl.textContent = isMonitoring ? '▶️' : '⏸️';
                    document.getElementById('status').textContent = isMonitoring ? 'Monitoring...' : 'Idle';
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }
        
        async function loadStatistics() {
            try {
                const response = await fetch('/api/statistics?days=30');
                const data = await response.json();
                
                if (data.success) {
                    const stats = data.statistics;
                    alert(`Statistics (Last 30 days):\\n\\nTotal Opportunities: ${stats.total_opportunities}\\nAverage Profit: ${stats.avg_profit?.toFixed(2)}%\\nBest Profit: ${stats.max_profit?.toFixed(2)}%`);
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }
    </script>
</body>
</html>"""
    
    return html


def initialize_app():
    """Initialize the Flask application"""
    global finder
    
    # Create templates directory
    import os
    os.makedirs('templates', exist_ok=True)
    
    # Write HTML template
    with open('templates/dashboard.html', 'w') as f:
        f.write(create_html_template())
    
    # Initialize finder
    finder = AdvancedArbitrageFinder(config=CONFIG)
    
    print("Dashboard initialized. Visit http://localhost:5000 to view.")


if __name__ == '__main__':
    initialize_app()
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
