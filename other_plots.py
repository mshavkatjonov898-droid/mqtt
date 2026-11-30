import json
import mysql.connector
import matplotlib.pyplot as plt


# STEP 1: Connect to MySQL
connection = mysql.connector.connect(
    host="127.0.0.1",
    port=3307,
    user="pythonuser",
    password="12",
    database="python_class"
)

cursor = connection.cursor()

# STEP 2: Retrieve Arduino temperature measurements
cursor.execute("""
    SELECT recorded_at, sensor_data
    FROM sensor_readings
    WHERE topic = 'arduino/thermo'
    ORDER BY recorded_at
""")

# STEP 3: Fetch records from MySQL
records = cursor.fetchall()

print("Number of records retrieved:", len(records))

# Close the database connection
cursor.close()
connection.close()

# STEP 4: Extract temperature measurements
times = []
temperatures = []

for recorded_at, sensor_data in records:

    if isinstance(sensor_data, str):
        data = json.loads(sensor_data)
    else:
        data = sensor_data

    temperature = data.get("temperature")

    if temperature is not None:
        times.append(recorded_at)
        temperatures.append(float(temperature))

# Check whether temperature data exists
if not temperatures:
    print("No temperature measurements found.")
    exit()

# STEP 5: Display graph selection menu
print("\nARDUINO TEMPERATURE VISUALIZATION")
print("--------------------------------")
print("1. Line chart")
print("2. Scatter plot")
print("3. Bar chart")
print("4. Histogram")
print("5. Box plot")
print("6. Area chart")

choice = input("\nSelect graph type (1-6): ")

# STEP 6: Create the selected graph
plt.figure(figsize=(10, 5))

match choice:

    case "1":
        plt.plot(times, temperatures, marker="o")
        plt.xlabel("Time")
        plt.ylabel("Temperature (°C)")

    case "2":
        plt.scatter(times, temperatures)
        plt.xlabel("Time")
        plt.ylabel("Temperature (°C)")

    case "3":
        plt.bar(times, temperatures, width=0.0005)
        plt.xlabel("Time")
        plt.ylabel("Temperature (°C)")

    case "4":
        plt.hist(
            temperatures,
            bins=10,
            edgecolor="black"
        )
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Frequency")

    case "5":
        plt.boxplot(temperatures)
        plt.ylabel("Temperature (°C)")

    case "6":
        plt.fill_between(
            times,
            temperatures,
            alpha=0.4
        )
        plt.plot(times, temperatures)
        plt.xlabel("Time")
        plt.ylabel("Temperature (°C)")

    case _:
        print("Invalid selection.")
        exit()

# STEP 7: Configure and display the graph
plt.title("Arduino Thermo - Temperature")

if choice in ("1", "2", "3", "6"):
    plt.xticks(rotation=45)

plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()