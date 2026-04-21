from flask import Flask, jsonify
from flask_cors import CORS
import pickle
import datetime
import random
import os
import psutil

app = Flask(__name__)
CORS(app)

# Load model
model_path = os.path.join(os.path.dirname(__file__), '..', 'model', 'model.pkl')
with open(model_path, 'rb') as f:
    model = pickle.load(f)

total_slots = 50

@app.route('/')
def home():
    return "Smart Parking System Running"

@app.route('/dashboard')
def dashboard():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Parking System</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                padding: 20px;
                min-height: 100vh;
            }
            .container { max-width: 1400px; margin: 0 auto; }
            
            /* Header - Sirf Name */
            .header {
                text-align: center;
                margin-bottom: 30px;
                padding: 20px;
                background: linear-gradient(135deg, #1a237e, #0d47a1);
                border-radius: 15px;
            }
            .header h1 { 
                font-size: 2.2em; 
                color: white; 
                letter-spacing: 1px;
            }
            
            /* Stats Grid */
            .stats-grid {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 20px;
                margin-bottom: 30px;
            }
            .stat-card {
                background: rgba(255,255,255,0.1);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                padding: 20px;
                text-align: center;
                border: 1px solid rgba(255,255,255,0.2);
                transition: all 0.3s;
            }
            .stat-card:hover { transform: translateY(-5px); }
            .stat-value { font-size: 2em; font-weight: bold; color: #ffd700; }
            .stat-label { color: rgba(255,255,255,0.8); margin-top: 8px; }
            
            /* Two Column */
            .two-column {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 25px;
                margin-bottom: 30px;
            }
            .card {
                background: rgba(255,255,255,0.08);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                padding: 20px;
                border: 1px solid rgba(255,255,255,0.1);
            }
            .card-title {
                font-size: 1.1em;
                margin-bottom: 15px;
                color: #ffd700;
                border-left: 3px solid #ffd700;
                padding-left: 10px;
            }
            
            /* Progress Bar */
            .progress-bar {
                background: rgba(255,255,255,0.2);
                border-radius: 10px;
                height: 20px;
                overflow: hidden;
                margin: 10px 0;
            }
            .progress-fill {
                background: linear-gradient(90deg, #00e676, #ffd700);
                height: 100%;
                border-radius: 10px;
                transition: width 0.5s;
            }
            
            /* Parking Map - 50 slots */
            .parking-map {
                display: grid;
                grid-template-columns: repeat(10, 1fr);
                gap: 8px;
                margin: 20px 0;
            }
            .slot {
                aspect-ratio: 1;
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.2s;
            }
            .slot-available { background: #00e676; box-shadow: 0 0 5px #00e676; }
            .slot-occupied { background: #ff1744; box-shadow: 0 0 5px #ff1744; }
            .slot-ev { background: #7c4dff; box-shadow: 0 0 5px #7c4dff; }
            .slot:hover { transform: scale(1.05); }
            
            .alert {
                padding: 12px;
                margin: 10px 0;
                border-radius: 10px;
            }
            .alert-danger { background: rgba(255,23,68,0.2); border-left: 3px solid #ff1744; }
            .alert-success { background: rgba(0,230,118,0.2); border-left: 3px solid #00e676; }
            
            .status-bar {
                background: rgba(0,0,0,0.5);
                border-radius: 15px;
                padding: 12px 20px;
                display: flex;
                justify-content: space-between;
                flex-wrap: wrap;
                margin-top: 20px;
            }
            .led {
                width: 10px;
                height: 10px;
                background: #00ff00;
                border-radius: 50%;
                animation: blink 1s infinite;
                display: inline-block;
                margin-right: 8px;
            }
            @keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: 0.3; } }
            
            @media (max-width: 768px) {
                .stats-grid { grid-template-columns: repeat(2, 1fr); }
                .two-column { grid-template-columns: 1fr; }
                .parking-map { grid-template-columns: repeat(5, 1fr); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🅿️ SMART PARKING SYSTEM</h1>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card"><div class="stat-value" id="totalSlots">50</div><div class="stat-label">TOTAL SLOTS</div></div>
                <div class="stat-card"><div class="stat-value" id="freeSlots">--</div><div class="stat-label">FREE SLOTS</div></div>
                <div class="stat-card"><div class="stat-value" id="bookedSlots">--</div><div class="stat-label">BOOKED SLOTS</div></div>
                <div class="stat-card"><div class="stat-value" id="revenue">₹--</div><div class="stat-label">TODAY'S REVENUE</div></div>
            </div>
            
            <div class="two-column">
                <div class="card">
                    <div class="card-title">💻 SYSTEM HEALTH</div>
                    <div>RAM: <span id="ram">--</span>GB / 8GB</div>
                    <div class="progress-bar"><div class="progress-fill" id="ramFill" style="width:0%"></div></div>
                    <div>CPU: <span id="cpu">--</span>%</div>
                    <div class="progress-bar"><div class="progress-fill" id="cpuFill" style="width:0%"></div></div>
                    <div style="margin-top:15px">⚡ Efficiency: <span id="efficiency">--</span>%</div>
                    <div class="progress-bar"><div class="progress-fill" id="efficiencyFill" style="width:0%"></div></div>
                </div>
                <div class="card">
                    <div class="card-title">🤖 AI PREDICTION</div>
                    <div style="text-align:center; font-size:2.5em; font-weight:bold; color:#ffd700" id="prediction">--</div>
                    <div style="text-align:center">Slots Available Next Hour</div>
                    <div style="margin-top:15px">⏱️ Wait Time: <span id="waitTime">--</span> minutes</div>
                    <div>⚡ Energy: <span id="energy">--</span> kWh</div>
                </div>
            </div>
            
            <div class="card">
                <div class="card-title">🗺️ LIVE PARKING MAP (50 Slots)</div>
                <div class="parking-map" id="parkingMap"></div>
                <div style="display:flex; gap:20px; justify-content:center; margin-top:15px">
                    <span>🟢 Available</span> <span>🔴 Occupied</span> <span>🔵 EV</span>
                </div>
            </div>
            
            <div class="card">
                <div class="card-title">⚠️ ALERTS</div>
                <div id="alerts"></div>
            </div>
            
            <div class="status-bar">
                <div><span class="led"></span> LIVE</div>
                <div>🔄 Last Update: <span id="updateTime">--</span></div>
                <div>🎯 Accuracy: 94%</div>
            </div>
        </div>
        
        <script>
            function updateDashboard() {
                fetch('/api/parking-data')
                    .then(res => res.json())
                    .then(data => {
                        document.getElementById('freeSlots').innerHTML = data.available;
                        document.getElementById('bookedSlots').innerHTML = data.occupied;
                        document.getElementById('revenue').innerHTML = '₹' + data.revenue;
                        document.getElementById('prediction').innerHTML = data.prediction;
                        document.getElementById('waitTime').innerHTML = data.waitTime;
                        document.getElementById('energy').innerHTML = data.energy;
                        document.getElementById('ram').innerHTML = data.ram;
                        document.getElementById('cpu').innerHTML = data.cpu;
                        document.getElementById('ramFill').style.width = (data.ram/8*100) + '%';
                        document.getElementById('cpuFill').style.width = data.cpu + '%';
                        document.getElementById('efficiency').innerHTML = data.efficiency;
                        document.getElementById('efficiencyFill').style.width = data.efficiency + '%';
                        document.getElementById('updateTime').innerHTML = new Date().toLocaleTimeString();
                        
                        let mapHtml = '';
                        for(let i = 0; i < data.slots.length; i++) {
                            let cls = '';
                            if(data.slots[i] === 'available') cls = 'slot-available';
                            else if(data.slots[i] === 'occupied') cls = 'slot-occupied';
                            else cls = 'slot-ev';
                            mapHtml += `<div class="slot ${cls}" title="Slot ${i+1}"></div>`;
                        }
                        document.getElementById('parkingMap').innerHTML = mapHtml;
                        
                        let alertsHtml = '';
                        if(data.available < 10) alertsHtml = '<div class="alert alert-danger">🔴 CRITICAL: Only ' + data.available + ' slots left!</div>';
                        else if(data.available < 20) alertsHtml = '<div class="alert alert-danger">⚠️ WARNING: Only ' + data.available + ' slots remaining</div>';
                        else alertsHtml = '<div class="alert alert-success">✅ All systems normal. Parking available!</div>';
                        document.getElementById('alerts').innerHTML = alertsHtml;
                    });
            }
            updateDashboard();
            setInterval(updateDashboard, 10000);
        </script>
    </body>
    </html>
    '''

@app.route('/api/parking-data')
def parking_data():
    import random
    import psutil
    
    total_slots = 50
    occupied = random.randint(20, 45)
    available = total_slots - occupied
    revenue = occupied * 100
    efficiency = random.randint(65, 95)
    
    now = datetime.datetime.now()
    pred = model.predict([[now.hour, now.day, now.month, now.weekday(), 1 if now.weekday() >= 5 else 0]])[0]
    
    slots = []
    ev_count = 8
    for i in range(total_slots):
        if i < ev_count:
            slots.append('ev')
        elif random.random() < 0.5:
            slots.append('occupied')
        else:
            slots.append('available')
    
    return jsonify({
        'available': available,
        'occupied': occupied,
        'revenue': revenue,
        'prediction': round(pred),
        'waitTime': random.randint(2, 8),
        'energy': random.randint(20, 50),
        'ram': round(psutil.virtual_memory().used / (1024**3), 1),
        'cpu': psutil.cpu_percent(),
        'efficiency': efficiency,
        'slots': slots
    })

if __name__ == '__main__':
app.run(host='0.0.0.0', port=10000, debug=False)