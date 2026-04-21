import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import pickle
from datetime import datetime

print("="*50)
print("SMART PARKING - PROFESSIONAL EDITION")
print("="*50)

# 50 slots ke liye data generate
np.random.seed(42)
dates = pd.date_range(start='2024-01-01', periods=720, freq='h')

parking_data = []
for date in dates:
    hour = date.hour
    is_weekend = date.weekday() >= 5
    
    if is_weekend:
        if 12 <= hour <= 20:
            occupancy = np.random.randint(30, 45)  # 50 slots me se
        else:
            occupancy = np.random.randint(15, 30)
    else:
        if 9 <= hour <= 11 or 17 <= hour <= 20:
            occupancy = np.random.randint(35, 48)
        elif hour <= 6 or hour >= 22:
            occupancy = np.random.randint(5, 20)
        else:
            occupancy = np.random.randint(20, 40)
    
    available = 50 - occupancy
    parking_data.append({
        'date': date,
        'hour': hour,
        'day': date.day,
        'month': date.month,
        'dayofweek': date.dayofweek,
        'is_weekend': 1 if is_weekend else 0,
        'occupancy': occupancy,
        'available': available
    })

df = pd.DataFrame(parking_data)

features = ['hour', 'day', 'month', 'dayofweek', 'is_weekend']
X = df[features]
y = df['available']

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("✅ Model trained successfully!")
print(f"✅ Total Slots: 50")
print(f"✅ Model saved as model.pkl")
print("="*50)