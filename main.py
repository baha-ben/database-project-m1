from heap_file import *
import json



#heap file test
file_name = "heapfile"

if os.path.exists(file_name):
    os.remove(file_name)

print("1: CREATE HEAP FILE")
create_heap_file(file_name)


print("2: READ PAGE")
page_data = read_page(file_name, 0)
print("Page size:", len(page_data))


print("3: APPEND PAGE")
new_page = b'\x00' * PAGE_SIZE
append_page(file_name, new_page)
print("Page count:", os.path.getsize(file_name) // PAGE_SIZE)


print("4: WRITE PAGE")
write_page(file_name, 0, page_data)
print("Page written successfully!")


print("5: CALCULATE FREE SPACE")
free_space = Calculate_free_space(page_data)
print("Free space:", free_space)


print("6: INSERT RECORDS")
records = ["Baha", "is", "here", "today", "!"]

for record in records:
    insert_record_to_file(file_name, record.encode('utf-8'))
    print("Inserted:", record)


print("7: GET RECORD FROM PAGE")
page_data = read_page(file_name, 0)
record = get_record_from_page(page_data, 0)
print("Retrieved:", record.decode('utf-8'))


print("8: GET RECORD FROM FILE")
record = get_record_from_file(file_name, 0, 2)
print("Retrieved:", record.decode('utf-8'))


print("9: GET ALL RECORDS FROM PAGE")
page_data = read_page(file_name, 0)
all_records = get_all_record_from_page(page_data)

for record in all_records:
    print(record.decode('utf-8'))


print("10: GET ALL RECORDS FROM FILE")
all_records = get_all_record_from_file(file_name)

for record in all_records:
    print(record.decode('utf-8'))


print("FINAL FILE INFORMATION")
print("File size:", os.path.getsize(file_name))
print("Page count:", os.path.getsize(file_name) // PAGE_SIZE)


print('=' * 80)

import json

with open("schema.json", "r") as f:
    schema = json.load(f)


# TEST 1: ENCODE RECORD

from record_manager02 import encode_record

employee = {
    "id": 1,
    "name": "Baha",
    "salary": 2500.5
}

data = encode_record(employee, "Employee", schema)

print(data)
print("Record size:", len(data))

print("=" * 80)


# TEST 2: DECODE RECORD

from record_manager02 import decode_record

decoded_employee = decode_record(data, "Employee", schema)

print("Decoded Record:", decoded_employee)

print("=" * 80)


# TEST 3: INSERT STRUCTURED RECORD

from record_manager02 import insert_structured_record

employees_to_insert = [
    {"id": 1, "name": "Baha", "salary": 2500.5},
    {"id": 2, "name": "Ali", "salary": 3000.0},
    {"id": 3, "name": "Ahmed", "salary": 4500.75},
    {"id": 4, "name": "Sara", "salary": 5000.0}
]

for employee in employees_to_insert:
    insert_structured_record("Employee", schema, employee)

print("=" * 80)


# TEST 4: READ ALL STRUCTURED RECORDS

from record_manager02 import read_all_structured_records

all_employees = read_all_structured_records("Employee", schema)

print("All Employees:")

for employee in all_employees:
    print(employee)
