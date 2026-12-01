import sys


def parse(text: str):
    
    return text.strip().splitlines()


def part1(data):
    linecount = 0
    commonIds = {}
    for item in data:
        if item in commonIds:
            val = commonIds[item]
            val += 1
            commonIds[item] = val
        else:
            commonIds[item] = 1
      
        linecount += 1

    print("LineCount: ",linecount)
    print("CommonIds: ", len(commonIds))

    sorted_ids = dict(sorted(commonIds.items(), key=lambda item: item[1], reverse=True))
    t3 = list(sorted_ids.items())[:3]

    print("Top 3 ids: ", t3[0][0], " ", t3[1][0], " " , t3[2][0])
    
    total = int(t3[0][0]) * int(t3[1][0]) * int(t3[2][0])
    print("Product: ", total)
    return None


def part2(data):
    linecount = 0
    commonIds = {}
    for item in data:
        if item in commonIds:
            val = commonIds[item]
            val += 1
            commonIds[item] = val
        else:
            commonIds[item] = 1

        linecount += 1

    print("LineCount: ",linecount)
    print("CommonIds: ", len(commonIds))

    sorted_ids = dict(sorted(commonIds.items(), key=lambda item: item[1], reverse=False))
    t3 = list(sorted_ids.items())[:3]

    print("Bottom 3 ids: ", t3[0][0], " ", t3[1][0], " " , t3[2][0])

    total = int(t3[0][0]) * int(t3[1][0]) * int(t3[2][0])
    print("Product: ", total)
    return None



    return None

def readFile(filename):
   print("Reading: ", filename)
   with open (filename) as f:
       read_data = f.read()
   return read_data

if __name__ == "__main__":
    read_data = readFile(sys.argv[1])
    data = parse(read_data)
#    with open(sys.argv[1]) as f:
#        data = parse(f.read())
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
