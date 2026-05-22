#!/usr/bin/env python
import os
import sys
from pathlib import Path


def _load_env(path):
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, _, v = line.partition('=')
        os.environ.setdefault(k.strip(), v.strip())


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'creativity_platform.settings')
    base = Path(__file__).resolve().parent
    _load_env(base / '.env.local')
    _load_env(base / '.env')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("Couldn't import Django.") from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
