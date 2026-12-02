"""Shared SmartClass application entry point."""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="SmartClass Pro")
    parser.add_argument("--role", choices=("admin", "user"), required=True)
    options, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]
    if options.role == "admin":
        import server
    else:
        import student


if __name__ == "__main__":
    main()
