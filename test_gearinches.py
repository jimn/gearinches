import pytest
from project import (
    gear_inches,
    convert_diameter_and_rpm_to_kph,
    convert_diameter_and_rpm_to_mph,
    generate_sequence,
)


def test_gear_inches():
    assert gear_inches(20, 30) == 600


def test_convert_diameter_and_rpm_to_kph():
    assert isinstance(convert_diameter_and_rpm_to_kph(50, 80, (48/16)), float)
    assert round(convert_diameter_and_rpm_to_kph(50, 20, (32/28)), 2) == 5.47
    with pytest.raises(TypeError):
        convert_diameter_and_rpm_to_kph(3, "cat")


def test_convert_diameter_and_rpm_to_mph():
    assert round(convert_diameter_and_rpm_to_mph(50, 80, (34/17)), 2) == 23.80
    assert round(convert_diameter_and_rpm_to_mph(27, 80, (52/11)), 2) == 30.38
    with pytest.raises(TypeError):
        convert_diameter_and_rpm_to_mph("foo")


def test_generate_sequence():
    assert generate_sequence(10,20,11) == [10,11,12,13,14,15,16,17,18,19,20]
    assert generate_sequence(11,25,7) == [11,13,14,17,19,22,25]
    assert generate_sequence(11,42,9) == [11,13,15,18,21,25,30,36,42]
