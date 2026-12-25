"""Show which value of a secret the agent uses, every five seconds.

    uv run python scripts/watch_secret.py atlassian-mcp-auth

Prints a fingerprint, a short code computed from the value: two values never
look alike, and the code reveals nothing. Give the secret a new version from
another terminal, and watch the fingerprint change. The agent keeps a value for
five minutes; this script shortens that to 20 seconds, so that you wait less.
"""

import hashlib
import sys
import time

from dotenv import load_dotenv

from app import secret_store


def main(name: str) -> None:
    load_dotenv()
    secret_store.MAX_AGE_SECONDS = 20
    print(f"Watching {name}. Press Ctrl+C to stop.", flush=True)
    while True:
        value = secret_store.get_secret(name)
        fingerprint = hashlib.sha256(value.encode()).hexdigest()[:8]
        print(f"{time.strftime('%H:%M:%S')}  {fingerprint}", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "atlassian-mcp-auth")
    except KeyboardInterrupt:
        pass
