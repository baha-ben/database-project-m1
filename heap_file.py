import os, struct

PAGE_SIZE = 4096  # Each page is 4 KB


def create_heap_file(file_name):
    if not os.path.exists(file_name):
        with open(file_name, 'wb') as f:
            f.write(b'\x00' * PAGE_SIZE)

        print("Heap file created successfully!")
    else:
        print("Heap file already exists!")


def read_page(file_name, page_number):
    file_size = os.path.getsize(file_name)
    last_page_number = file_size // PAGE_SIZE - 1

    if page_number > last_page_number:
        raise ValueError("Page does not exist")

    with open(file_name, 'rb') as f:
        f.seek(page_number * PAGE_SIZE)
        page_data = f.read(PAGE_SIZE)

    return page_data


def append_page(file_name, page_data):
    if len(page_data) != PAGE_SIZE:
        raise ValueError("Invalid page size")

    with open(file_name, 'ab') as f:
        f.write(page_data)


def write_page(file_name, page_number, page_data):
    file_size = os.path.getsize(file_name)
    last_page_number = file_size // PAGE_SIZE - 1

    if page_number > last_page_number:
        raise ValueError("Page does not exist")

    if len(page_data) != PAGE_SIZE:
        raise ValueError("Invalid page size")

    with open(file_name, 'r+b') as f:
        f.seek(page_number * PAGE_SIZE)
        f.write(page_data)



def Calculate_free_space(page_data):

    slot_count = int.from_bytes(
        page_data[4092:4094],
        'big'
    )

    free_space_offset = int.from_bytes(
        page_data[4094:4096],
        'big'
    )

    slot_table_size = slot_count * 4

    free_space = 4092 - slot_table_size - free_space_offset

    return free_space

def insert_record_data_to_page_data(page_data, record_data):

    free_space = Calculate_free_space(page_data)
    record_length = len(record_data)

    if free_space < record_length + 4:
        raise ValueError("Not enough free space")

    free_space_offset = int.from_bytes(
        page_data[4094:4096],
        'big'
    )

    slot_count = int.from_bytes(
        page_data[4092:4094],
        'big'
    )

    # Insert record data
    page_data = (
        page_data[:free_space_offset]
        + record_data
        + page_data[free_space_offset + record_length:]
    )

    # Create a new slot
    slot_count += 1
    slot_position = 4092 - slot_count * 4

    page_data = (
        page_data[:slot_position]
        + free_space_offset.to_bytes(2, 'big')
        + record_length.to_bytes(2, 'big')
        + page_data[slot_position + 4:]
    )

    # Update slot count
    page_data = (
        page_data[:4092]
        + slot_count.to_bytes(2, 'big')
        + page_data[4094:]
    )

    # Update free space offset
    free_space_offset += record_length

    page_data = (
        page_data[:4094]
        + free_space_offset.to_bytes(2, 'big')
    )

    return page_data


def insert_record_to_file(file_name, record_data):

    file_size = os.path.getsize(file_name)
    page_count = file_size // PAGE_SIZE

    record_length = len(record_data)

    if record_length + 4 > 4092:
        raise ValueError("Record is too large")

    # Search for a page with enough free space
    for i in range(page_count):

        page_data = read_page(file_name, i)

        free_space = Calculate_free_space(page_data)

        if free_space >= record_length + 4:

            page_data = insert_record_data_to_page_data(
                page_data,
                record_data
            )

            write_page(file_name, i, page_data)

            return

    # Create a new page if no page has enough free space
    new_page = b'\x00' * PAGE_SIZE

    new_page = insert_record_data_to_page_data(
        new_page,
        record_data
    )

    append_page(file_name, new_page)

def get_record_from_page(page_data, record_id):

    slot_count = int.from_bytes(
        page_data[4092:4094],
        'big'
    )

    if record_id < 0 or record_id >= slot_count:
        raise ValueError("Record does not exist")

    slot_position = 4092 - (record_id + 1) * 4

    record_offset = int.from_bytes(
        page_data[slot_position:slot_position + 2],
        'big'
    )

    record_length = int.from_bytes(
        page_data[slot_position + 2:slot_position + 4],
        'big'
    )

    record_data = page_data[
        record_offset:record_offset + record_length
    ]

    return record_data

def get_record_from_file(file_name, page_number, record_id):

    page_data = read_page(file_name, page_number)

    record_data = get_record_from_page(
        page_data,
        record_id
    )

    return record_data

def get_all_record_from_page(page_data):

    records = []

    slot_count = int.from_bytes(
        page_data[4092:4094],
        'big'
    )

    for record_id in range(slot_count):

        record_data = get_record_from_page(
            page_data,
            record_id
        )

        records.append(record_data)

    return records

def get_all_record_from_file(file_name):

    records = []

    file_size = os.path.getsize(file_name)
    page_count = file_size // PAGE_SIZE

    for i in range(page_count):

        page_data = read_page(file_name, i)

        page_records = get_all_record_from_page(page_data)

        records.extend(page_records)

    return records