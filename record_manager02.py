import json
import struct
from heap_file import create_heap_file, insert_record_to_file
from heap_file import get_all_record_from_file

def encode_record(record_dict, table_name, schema):

    table = None

    for t in schema["tables"]:
        if t["table_name"] == table_name:
            table = t
            break

    if table is None:
        raise ValueError("Table not found")

    record_bytes = b""

    for field in table["fields"]:

        field_name = field["name"]
        field_type = field["type"]
        value = record_dict[field_name]

        if field_type == "int":
            record_bytes += struct.pack("<i", value)

        elif field_type == "float":
            record_bytes += struct.pack("<f", value)

        elif field_type.startswith("char"):
            size = int(field_type[5:-1])
            encoded = value.encode("utf-8")
            encoded = encoded[:size]
            record_bytes += encoded.ljust(size, b"\x00")

        elif field_type.startswith("varchar"):
            size = int(field_type[8:-1])
            encoded = value.encode("utf-8")

            if len(encoded) > size:
                raise ValueError("String too long")

            record_bytes += struct.pack("B", len(encoded))
            record_bytes += encoded.ljust(size, b"\x00")

    return record_bytes

def decode_record(record_bytes, table_name, schema):

    table = None

    for t in schema["tables"]:
        if t["table_name"] == table_name:
            table = t
            break

    if table is None:
        raise ValueError("Table not found")

    record = {}
    offset = 0

    for field in table["fields"]:

        field_name = field["name"]
        field_type = field["type"]

        if field_type == "int":
            value = struct.unpack("<i", record_bytes[offset:offset+4])[0]
            offset += 4

        elif field_type == "float":
            value = struct.unpack("<f", record_bytes[offset:offset+4])[0]
            offset += 4

        elif field_type.startswith("char"):
            size = int(field_type[5:-1])
            value = record_bytes[offset:offset+size].decode("utf-8").rstrip("\x00")
            offset += size

        elif field_type.startswith("varchar"):
            size = int(field_type[8:-1])
            length = struct.unpack("B", record_bytes[offset:offset+1])[0]
            offset += 1

            value = record_bytes[offset:offset+length].decode("utf-8")
            offset += size

        record[field_name] = value

    return record

def insert_structured_record(table_name, schema, record_dict):

    table = None

    for t in schema["tables"]:
        if t["table_name"] == table_name:
            table = t
            break

    if table is None:
        raise ValueError("Table not found")

    file_name = table["file_name"]

    create_heap_file(file_name)

    record_data = encode_record(record_dict, table_name, schema)

    insert_record_to_file(file_name, record_data)

    print("Record inserted successfully!")


def read_all_structured_records(table_name, schema):

    table = None

    for t in schema["tables"]:
        if t["table_name"] == table_name:
            table = t
            break

    if table is None:
        raise ValueError("Table not found")

    file_name = table["file_name"]

    records_data = get_all_record_from_file(file_name)

    records = []

    for record_data in records_data:
        record = decode_record(record_data, table_name, schema)
        records.append(record)

    return records