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

# STEP 2: Retrieve Arduino temperature data
cursor.execute("""
    SELECT recorded_at, sensor_data
    FROM sensor_readings
    WHERE topic = 'arduino/thermo'
    ORDER BY recorded_at
""")

# STEP 3: Store retrieved records
records = cursor.fetchall()

print("Number of records:", len(records))

# Close database connection
cursor.close()
connection.close()

# STEP 4: Process sensor measurements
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

# STEP 5: Visualize temperature measurements
if temperatures:

    plt.plot(times, temperatures, marker="o")

    plt.title("Arduino Thermo - Temperature")
    plt.xlabel("Time")
    plt.ylabel("Temperature (°C)")

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

else:
    print("No temperature measurements found.")