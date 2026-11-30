import mysql.connector


connection = mysql.connector.connect(
    host="127.0.0.1",
    port=3307,
    user="pythonuser",
    password="12",
    database="python_class"
)

cursor = connection.cursor()

cursor.execute("""
    SELECT recorded_at, sensor_data
    FROM sensor_readings
    WHERE topic = 'arduino/thermo'
    ORDER BY recorded_at
""")

records = cursor.fetchall()

for record in records[:10]:
    print(record)

cursor.close()
connection.close()