import sys


def parse(text: str):
    return text.strip().splitlines()




MAP = "roygbv"

def part1(data):
    steps = 0
    position = 0

    for p in data:
        waypoint = MAP.index(p)
        if waypoint == position:
            distance = len(MAP)
            steps += distance
        elif waypoint > position:
            distance = waypoint - position
            steps += distance
            position = waypoint
        else:
            distance = len(MAP) - (position - waypoint)
            steps += distance
            position = waypoint
        
    return steps


# Feels like cheating
SORTEDMAP = "rvbgyo"

def part2(data):
    waypoints = {}
    for c in SORTEDMAP:
        waypoints[c] = 0

    for w in data:

        v = waypoints[w]
        v += 1
        waypoints[w] = v

    sortedData = ''
    for c in SORTEDMAP:
        sortedData += c * waypoints[c]

    
    return part1(sortedData) 
   


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        data = parse(f.read())
    print("Part 1:", part1(data[0]))
    print("Part 2:", part2(data[0]))
