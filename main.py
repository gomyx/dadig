"""dadig - crs guess for geographic coordinates, in Python"""
import sys

def run(args: list[str]) -> int:
    print("dadig: crs-guess ok", len(args))
    return 0

if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
