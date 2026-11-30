import mysql.connector
connection = mysql.connector.connect(
host="127.0.0.1",
port=3307,
user="pythonuser",
password="12",
database="python_class"
)
cursor = connection.cursor()
cursor.execute("SELECT id, name, grade FROM students")
students = cursor.fetchall()
for student in students:
    print(student)
cursor.close()
connection.close()