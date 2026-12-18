from record_manager02 import insert_structured_record, read_all_structured_records

def parse_select_query(query, schema):

    query = query.strip().rstrip(";")

    parts = query.split("FROM")

    fields_part = parts[0].replace("SELECT", "").strip()

    fields = fields_part.split(",")

    fields = [field.strip() for field in fields]

    table_part = parts[1].strip()

    table = table_part.split("WHERE")[0].strip()

    # Check if table exists
    table_schema = None

    for t in schema["tables"]:
        if t["table_name"] == table:
            table_schema = t
            break

    if table_schema is None:
        raise ValueError("Table not found")

    # Check fields
    available_fields = [field["name"] for field in table_schema["fields"]]

    if fields == ["*"]:
        fields = available_fields

    for field in fields:
        if field not in available_fields:
            raise ValueError("Field not found: " + field)

    # Extract WHERE condition
    condition_part = table_part.split("WHERE")[1].strip()

    condition_parts = condition_part.split("=")

    condition_field = condition_parts[0].strip()

    condition_value = int(condition_parts[1].strip())

    if condition_field not in available_fields:
        raise ValueError("Condition field not found")

    condition = {
        "field": condition_field,
        "value": condition_value
    }

    result = {
        "fields": fields,
        "table": table,
        "condition": condition
    }

    return result

def parse_insert_query(query, schema):

    query = query.strip().rstrip(";")

    parts = query.split("VALUES")

    table_fields_part = parts[0].replace("INSERT INTO", "").strip()

    values_part = parts[1].strip()

    table = table_fields_part.split("(")[0].strip()

    fields_part = table_fields_part.split("(")[1].replace(")", "").strip()

    fields = fields_part.split(",")

    fields = [field.strip() for field in fields]

    values_part = values_part.replace("(", "").replace(")", "")

    values = values_part.split(",")

    values = [value.strip().strip("'") for value in values]

    result = {
        "table": table,
        "fields": fields,
        "values": values
    }

    return result


def execute_query(query, schema):

    query = query.strip()

    if query.upper().startswith("SELECT"):

        parsed = parse_select_query(query, schema)

        records = read_all_structured_records(parsed["table"], schema)

        result = []

        for record in records:

            if record[parsed["condition"]["field"]] == parsed["condition"]["value"]:

                selected_record = {}

                for field in parsed["fields"]:
                    selected_record[field] = record[field]

                result.append(selected_record)

        return result

    elif query.upper().startswith("INSERT"):

        parsed = parse_insert_query(query, schema)

        table_schema = None

        for t in schema["tables"]:
            if t["table_name"] == parsed["table"]:
                table_schema = t
                break

        record = {}

        for i in range(len(parsed["fields"])):

            field = parsed["fields"][i]
            value = parsed["values"][i]

            for f in table_schema["fields"]:
                if f["name"] == field:

                    if f["type"] == "int":
                        value = int(value)

                    elif f["type"] == "float":
                        value = float(value)

                    break

            record[field] = value

        insert_structured_record(parsed["table"], schema, record)

        return "Record inserted successfully!"

    else:
        raise ValueError("Unsupported query")

