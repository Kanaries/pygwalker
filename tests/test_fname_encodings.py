from pygwalker.services.fname_encodings import base36encode, fname_decode, fname_encode, base36decode, rename_columns


def test_base36_encode():
    assert base36encode("hello") == "5PZCSZU7"
    assert base36encode("hello world") == "FUVRSIVVNFRBJWAJO"
    assert base36encode("") == "0"


def test_base36_decode():
    assert base36decode("5PZCSZU7") == "hello"
    assert base36decode("FUVRSIVVNFRBJWAJO") == "hello world"
    assert base36decode("0") == ""


def test_fname_encode():
    assert fname_encode("city") == "GW_RKZXIX"
    assert fname_encode("student_1") == "GW_CHGZ1K89ZCF86P"
    assert fname_encode("class_3") == "GW_7NJX6443QYB"


def test_fname_decode():
    assert fname_decode("GW_RKZXIX") == "city"
    assert fname_decode("GW_CHGZ1K89ZCF86P") == "student_1"
    assert fname_decode("GW_7NJX6443QYB") == "class_3"


def test_rename_columns_handles_tuples_non_strings_and_collisions():
    assert rename_columns([(1, 2), (1, 3)]) == ["1_2", "1_3"]
    assert rename_columns([("city", ""), ("val", "sum"), ("a\\b", "c"), 0]) == [
        "city",
        "val_sum",
        "a-b_c",
        "0",
    ]
    assert rename_columns([("a", "b"), ("a", "b"), "a_b_1"]) == ["a_b", "a_b_1", "a_b_1_1"]
    assert rename_columns(["", ("", "")]) == ["", "_"]
