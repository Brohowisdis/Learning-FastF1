import fastf1
from matplotlib import pyplot as plt

fastf1.Cache.enable_cache(r'C:\Users\antti\OneDrive\Desktop\F1\cache_directory')

# Get basic inputs
year = int(input("Enter Year: "))
gp = input("Enter Grand Prix name (e.g. 'Spanish Grand Prix' or 'Spain'): ")
session_type = input("Session (FP1/FP2/FP3/Q/R): ").strip()

# number of drivers (ensure numeric)
try:
    choice = int(input("Would you like telemetry of 1 or 2 drivers? (Enter 1 or 2): "))
except ValueError:
    print("Invalid choice, defaulting to 1 driver.")
    choice = 1

if choice == 1:
    drivers = [input("Input driver abbreviation: ").upper()]
elif choice == 2:
    drivers = [input("Input first driver abbreviation: ").upper(),
               input("Input second driver abbreviation: ").upper()]
else:
    print("Invalid number, defaulting to 1 driver.")
    drivers = [input("Input driver abbreviation: ").upper()]

# Load session and telemetry
session = fastf1.get_session(year, gp, session_type)
session.load()

for d in drivers:
    laps = session.laps.pick_drivers(d)
    if laps.empty:
        print(f"No laps found for {d} in {year} {gp} {session_type}")
        continue
    fastest = laps.pick_fastest()
    tel = fastest.get_telemetry()
    plt.plot(tel['Distance'], tel['Speed'], label=f"{d} ({fastest['LapTime']})")

plt.xlabel('Distance (m)')
plt.ylabel('Speed (km/h)')
plt.title(f"Telemetry {year} {gp} {session_type}")
plt.legend()
plt.show()


#Throttle and brake telemetry 

for d in drivers: 
    laps = session.laps.pick_drivers(d)
    if laps.empty:
        print(f"No laps for {d} in {year} {gp} {session_type}")
        continue 
    fastest = laps.pick_fastest()
    tel = fastest.get_telemetry()
    plt.figure()
    plt.plot(tel['Distance'], tel['Throttle'], label=f"{d} ({fastest['LapTime']})")
plt.xlabel('Distance (m)')
plt.ylabel('Throttle (%)')
plt.title(f"Throttle telemetry {year} {gp} {session_type}")
plt.legend()
plt.show()

