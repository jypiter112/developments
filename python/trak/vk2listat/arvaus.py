import random, sys

if len(sys.argv) < 2:
    exit(-1)
maxx = sys.argv[1]

print(f"Arvaa luku väliltä 1-{maxx}")
n = random.randint(1, int(maxx))
while(g := int(input("Arvaa: "))) != n:
    print("Suurempi" if g < n else "Pienempi")
print("Oikein")
