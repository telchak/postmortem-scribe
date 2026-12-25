"""Ask for an Atlassian API token and print the header that carries it.

    uv run python scripts/atlassian_header.py you@example.com | <command that stores it>

You type the token at a hidden prompt, so it shows neither on your screen nor in
your shell history. Always pipe the output: it contains the token.
"""

import base64
import getpass
import sys


def main(email: str) -> None:
    token = getpass.getpass("Atlassian API token (hidden): ")
    credentials = base64.b64encode(f"{email}:{token}".encode()).decode()
    print(f"Basic {credentials}", end="")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/atlassian_header.py you@example.com")
    main(sys.argv[1])
