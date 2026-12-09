"""Allow execution via `python -m ovital_sources`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
