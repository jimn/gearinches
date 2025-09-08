import argparse
import sys
import re
from tabulate import tabulate
import numpy


def main():
    input = get_input_args()

    # defaults
    cassette = [11, 12, 14, 16, 18, 21, 24, 28, 32]  # default XT 9 speed
    chainrings = [28, 38, 48]  # triple!  aaaaaaaahhhhh!
    diameter = 27.0

    # gather data and determine what we're doing
    if input.chainrings:
        chainring_input = re.split(r"\D+", str(input.chainrings))
        chainrings = list(map(int, chainring_input))
    if input.cassette:
        cassette = re.split(r"\D+", str(input.cassette))
    elif input.cassette_speeds:
        # we need a range as well
        try:
            low, high = re.split(r"\D+", str(input.cassette_range))
        except ValueError:
            sys.exit("cassette speeds should be a range, such as '11-36'")

        try:
            cassette = generate_sequence(int(low), int(high), int(input.cassette_speeds))
        except ValueError:
            sys.exit("invalid input specifying cassette speeds and range.  use -h for more info.")

    # width and erd
    if input.erd and input.width:
        diameter = (int(input.erd) + float(input.width) + float(input.width)) / 25.4
    elif input.erd and not input.width:
        sys.exit("You must also specify tire width with --width")
    elif not input.erd and input.width:
        sys.exit("You must also specify effective rim diameter with --erd")

    label = "Gear Inches"
    if input.mph_at_rpm:
        if not input.rpm:
            sys.exit("MPH needs RPM input (--rpm)")
        label = f"MPH at {input.rpm} rpm"
    elif input.kph_at_rpm:
        if not input.rpm:
            sys.exit("KPH needs RPM input (--rpm)")
        label = f"KPH at {input.rpm} rpm"

    # assemble the data into a table for output
    header_row = [label] + cassette
    table = [header_row]
    for ring in chainrings:
        row = [ring]
        for cog in cassette:
            if input.mph_at_rpm:
                row = row + [
                    round(
                        convert_diameter_and_rpm_to_mph(
                            diameter, int(input.rpm), float(ring / cog)
                        ),
                        2,
                    )
                ]
            elif input.kph_at_rpm:
                row = row + [
                    round(
                        convert_diameter_and_rpm_to_kph(
                            diameter, int(input.rpm), float(ring / cog)
                        ),
                        2,
                    )
                ]
            else:
                row = row + [round(gear_inches(diameter, float(int(ring) / int(cog))), 2)]
        table.append(row)

    if input.tall:
        table[0][0] = ""
        print_table(numpy.swapaxes(table,0,1))
    else:
        print_table(table)


def gear_inches(diameter: float, ratio: float):
    # formula is ratio * diameter but I wanted to put in a function
    return ratio * diameter


# returns an argparse.NameSpace object
def get_input_args():
    help_epilog = f"Happy pedaling!"
    parser = argparse.ArgumentParser(
        prog="project.py",
        description="A command-line gear inch calculator",
        epilog=help_epilog,
    )
    cass_cogs_group = parser.add_argument_group(
        "cogs n rings", "specifying cassette cogs and chainrings"
    )
    cass_cogs_group.add_argument(
        "-c",
        "--cassette",
        help="A list of cog tooth counts separated by non-numberic characters i.e.: '11,12,14,16,18,21,26,32'",
    )
    cass_cogs_group.add_argument(
        "-r", "--chainrings", help="A list of chainrings or a single chainring"
    )

    # cassette range and speeds
    range_speeds_group = parser.add_argument_group(
        "range", "specifying a cassette range instead of specifying individual cogs"
    )
    range_speeds_group.add_argument(
        "-a",
        "--cassette-range",
        help="Two numbers separated by a dash, such as '11-32', to be used with -s to determine speeds",
    )
    range_speeds_group.add_argument(
        "-s",
        "--cassette-speeds",
        help="How many cogs does this cassette have, to be used with -a.",
    )

    # wheel arguments
    wheel_group = parser.add_argument_group("wheel specs", "specify rin and tire width")
    wheel_group.add_argument("-w", "--width", help="Tire width in mm, eg. '28'")
    wheel_group.add_argument(
        "-e",
        "--erd",
        help="Effective Rim Diameter, specified in mm.  this is 559 for a '26\"' rim, '622' for a 700c rim, etc.",
    )

    # miles or kilometers per hour
    speed_group = parser.add_argument_group(
        "speed", "get speed at rpm instead of gear inches"
    )
    speed_group.add_argument(
        "--mph-at-rpm",
        action="store_true",
        help="Display speed at a given rpm, instead of gear inches.",
    )
    speed_group.add_argument(
        "--kph-at-rpm",
        action="store_true",
        help="Display speed at a given rpm, instead of gear inches.",
    )
    speed_group.add_argument(
        "--rpm",
        help="If calculating speed instead of gear inches, enter rpm. Defaults to 90 rpm.",
    )

    parser.add_argument("-t", "--tall", action="store_true", help="align output vertically, for printing and attaching to top tube")

    return parser.parse_args()


# return a float
def convert_diameter_and_rpm_to_kph(diameter: float, rpm: int, ratio: float):
    k_inches = 39370.08
    circumference = diameter * 3.1415926535
    rph = float(rpm * 60)
    return (circumference * rph * ratio) / k_inches


# return a float
def convert_diameter_and_rpm_to_mph(diameter: float, rpm: int, ratio: float):
    m_inches = 63360
    circumference = diameter * 3.14159
    rph = rpm * 60
    return float(circumference) * rph * ratio / m_inches


def print_table(data):
    print(tabulate(data, headers="firstrow", tablefmt="grid"))


def generate_sequence(start: int, end: int, steps: int):
    if steps < 2:
        return [start] if steps == 1 else []

    # Compute approximate ratio for geometric progression by doing end/start to
    # the power of steps as a fraction
    ratio = (end / start) ** (1 / (steps - 1))

    seq = [start]
    for i in range(1, steps - 1):
        # Ideal geometric progression step
        val = start * (ratio**i)
        # Round to nearest integer
        seq.append(round(val))
    seq.append(end)

    # Remove duplicates that ocurred when rounding with a small ratio while preserving order
    result = []
    for x in seq:
        if not result or result[-1] != x:
            result.append(x)

    # If we lost some steps due to duplicates, pad by filling gaps linearly
    while len(result) < steps:
        # insert extra numbers between the largest gaps
        diffs = [(result[i + 1] - result[i], i) for i in range(len(result) - 1)]
        max_gap, idx = max(diffs)
        # the // operator divides the first number by the second number and rounds
        # the result down to the nearest integer
        new_val = (result[idx] + result[idx + 1]) // 2
        if new_val not in result:
            result.insert(idx + 1, new_val)
        else:
            break  # can't insert without duplicate

    return result


if __name__ == "__main__":
    main()
