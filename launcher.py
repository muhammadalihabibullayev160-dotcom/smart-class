import argparse
from desktop import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SmartClass Pro")
    parser.add_argument("--role", choices=("admin", "user"), required=True)
    options, server_args = parser.parse_known_args()
    run(options.role, server_args)
