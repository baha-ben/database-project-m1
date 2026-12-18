
import json

from query_processor03 import parse_select_query


# Load schema
with open("schema.json", "r") as f:
    schema = json.load(f)


print("===== TEST 1: SELECT SPECIFIC FIELDS =====")

query = "SELECT name, salary FROM Employee WHERE id = 3;"

result = parse_select_query(query, schema)

print(result)


print("=" * 60)


print("===== TEST 2: SELECT ALL FIELDS =====")

query = "SELECT * FROM Employee WHERE id = 3;"

result = parse_select_query(query, schema)

print(result)


print("=" * 60)


print("===== TEST 3: INVALID TABLE =====")

query = "SELECT name FROM Student WHERE id = 3;"

try:
    result = parse_select_query(query, schema)
    print(result)

except ValueError as e:
    print("Error:", e)


print("=" * 60)


print("===== TEST 4: INVALID FIELD =====")

query = "SELECT age FROM Employee WHERE id = 3;"

try:
    result = parse_select_query(query, schema)
    print(result)

except ValueError as e:
    print("Error:", e)


from query_processor03 import parse_insert_query

print("===== TEST 5: INSERT QUERY =====")

query = "INSERT INTO Employee (id, name, salary) VALUES (4, 'Alice', 4500);"

result = parse_insert_query(query, schema)

print(result)



from query_processor03 import execute_query

print("===== TEST 7: EXECUTE SELECT =====")

query = "SELECT name, salary FROM Employee WHERE id = 3;"

result = execute_query(query, schema)

for record in result:
    print(record)

print("===== TEST 8: EXECUTE INSERT =====")

query = "INSERT INTO Employee (id, name, salary) VALUES (10, 'Alice', 4500);"

result = execute_query(query, schema)

print(result)

print("===== TEST 9: VERIFY INSERT =====")

query = "SELECT * FROM Employee WHERE id = 10;"

result = execute_query(query, schema)

for record in result:
    print(record)