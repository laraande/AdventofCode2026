import sys


def parse(text: str):
    return text.strip().splitlines()


def part1(data):
    return None


def part2(data):
    return None


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        data = parse(f.read())
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
