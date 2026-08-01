#Importing the required libraries

import fastf1 
import matplotlib.pyplot as plt 
from sklearn.linear_model import LinearRegression
import os
import pandas as pd

#Setting pandas to display all columns in the output
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# 1. Define the cache directory
cache_dir = 'cache_directory'

# 2. Create the folder if it doesn't exist yet
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir)

# 3. Enable the cache
fastf1.Cache.enable_cache(cache_dir)

def get_numeric_input(prompt, is_int=False):
    while True:
        try:
            val = input(prompt).strip()
            if not val:  # If the user just hits Enter without typing
                print("  ⚠️ Please enter a number!")
                continue
            return int(val) if is_int else float(val)
        except ValueError:
            print("  ❌ Invalid number! Please enter a valid number (e.g., 25 or 28.45).")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting program...")
            raise SystemExit
# Get basic inputs 
# --- SAFE SESSION LOADING LOOP ---
while True:
    try:
        print("\n--- Enter Session Details ---")
        year = get_numeric_input("Enter Year (e.g. 2023): ", is_int=True)
        gp = input("Enter Grand Prix name (e.g. 'Spanish Grand Prix' or 'Spain'): ").strip()
        session_type = input("Session (FP1/FP2/FP3/Q/R): ").strip()

        print("Loading session data from FastF1... (this might take a moment)")
        session = fastf1.get_session(year, gp, session_type)
        session.load()
        print("✅ Session loaded successfully!")
        break  # Exit loop if session loads without errors
    except Exception as e:
        print(f"\n❌ Error loading session! ({e})")
        print("Please check the Year, Grand Prix name, or Session type and try again.\n")

# --- SAFE DRIVER & LAPS SELECTION LOOP ---
while True:
    try:
        driver = input("\nInput driver abbreviation (e.g. VER, HAM, LEC): ").strip().upper()
        number_of_laps = get_numeric_input("Enter number of laps to analyze: ", is_int=True)

        # Pick clean laps for driver
        driver_laps = session.laps.pick_drivers(driver)
        if len(driver_laps) == 0:
            print(f"❌ Driver '{driver}' not found in this session! Please try again.")
            continue

        laps = driver_laps.pick_quicklaps().sort_values(by='LapNumber').head(number_of_laps).copy()
        
        if len(laps) == 0:
            print("❌ No quick laps found for this driver/count. Try requesting fewer laps or another driver.")
            continue

        print(f"✅ Found {len(laps)} clean laps for {driver}!")
        break
    except Exception as e:
        print(f"❌ Error getting driver laps: {e}. Please try again.")

#Load session and telemetry
session = fastf1.get_session(year, gp, session_type)
session.load()

# Drops out-laps, in-laps, and extreme anomalies automatically
laps = session.laps.pick_drivers(driver).pick_quicklaps().sort_values(by='LapNumber').head(number_of_laps)

# Map tyre compounds to numerical values for regression analysis
compound_map = {
    'SOFT': 1,
    'MEDIUM': 2,
    'HARD': 3,
    'INTERMEDIATE': 4,
    'WET': 5
}
laps['CompoundNumeric'] = laps['Compound'].map(compound_map)
laps.to_csv(r"C:\Users\antti\OneDrive\Desktop\F1\full_f1_session_laps_v2.csv", index=False)
os.startfile(r"C:\Users\antti\OneDrive\Desktop\F1\full_f1_session_laps_v2.csv")

# Convert Booleans to 1/0
laps['DeletedNumeric'] = laps['Deleted'].astype(int)
laps['FreshTyreNumeric'] = laps['FreshTyre'].astype(int)

# Convert Sector times to seconds for regression analysis
laps['Sector1Time'] = laps['Sector1Time'].dt.total_seconds()    
laps['Sector2Time'] = laps['Sector2Time'].dt.total_seconds()
laps['Sector3Time'] = laps['Sector3Time'].dt.total_seconds()    

X = laps[['LapNumber', 'TyreLife', 'Stint', 'CompoundNumeric', 'DeletedNumeric', 'FreshTyreNumeric', 'Sector1Time', 'Sector2Time', 'Sector3Time', 'SpeedI1', 'SpeedI2', 'SpeedFL', 'SpeedST' ]].values.reshape(-1, 13)  # Features: LapNumber, TyreLife, Stint, Compound, Deleted or not.
y = laps['LapTime'].dt.total_seconds().values.reshape(-1, 1)
split = int(0.8 * len(X))  # 80% for training, 20% for testing
X_train, X_test = X[:split], X[split:]
Y_train, Y_test = y[:split], y[split:]
model = LinearRegression()
model.fit(X_train, Y_train)

while True:
    print("\n--- Predict a New Lap Time ---")
    user_choice = input("Would you like to predict a lap time? (y/n): ").strip().lower()
    
    if user_choice == 'y':
        print("Enter the following details for prediction:")

    try: 
        lap_number = int(input("Lap Number: ")) 
        tyre_life = int(input("Tyre Life (in laps): "))
        stint = int(input("Stint Number: "))    
        print("\nCompound Codes: 1 = SOFT | 2 = MEDIUM | 3 = HARD | 4 = INTERMEDIATE | 5 = WET")
        compound = float(input("Enter Compound Number (1-5): "))
        fresh = float(input("Is it a fresh tire set? (1 = Yes, 0 = No): "))
        deleted = float(input("Is the lap deleted? (1 = Yes, 0 = No): "))
        sec1 = float(input("Sector 1 Time (in seconds): "))
        sec2 = float(input("Sector 2 Time (in seconds): "))
        sec3 = float(input("Sector 3 Time (in seconds): "))
        spdt1 = float(input("Speed at Sector 1 (in km/h): "))
        spdt2 = float(input("Speed at Sector 2 (in km/h): "))
        spdfl = float(input("Speed at Finish Line (in km/h): "))
        spdst = float(input("Speed at Start Line (in km/h): "))
        
        #Building the input array for prediction
        input_data = [[lap_number, tyre_life, stint, compound, deleted, fresh, sec1, sec2, sec3, spdt1, spdt2, spdfl, spdst]]  # Assuming the last feature is unknown (set to 0)   

        #Predicting the lap time
        predicted_lap_time = model.predict(input_data)
        predicted_seconds = predicted_lap_time[0][0]
        minutes = int(predicted_seconds // 60)
        seconds = predicted_seconds % 60
        print(f"Predicted Lap Time: {minutes}:{seconds:.3f}")
        
    except ValueError:
        print("❌ Invalid input! Please enter valid numerical values.")

    else:
        print("Exiting the prediction loop.")
        break
    
