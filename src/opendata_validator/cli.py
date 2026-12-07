import argparse
import json
import sys
from dataclasses import asdict
from .core import validate_csv


def main(argv=None):
    parser = argparse.ArgumentParser(description='Validate local UTF-8 CSV')
    parser.add_argument('file')
    parser.add_argument('--required', action='append', default=[])
    parser.add_argument('--unique', action='append', default=[])
    parser.add_argument('--delimiter', default=',')
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1 or args.delimiter in '\r\n':
        parser.error('delimiter must be one non-newline character')
    try:
        with open(args.file, encoding='utf-8-sig', newline='') as stream:
            issues = validate_csv(stream, args.required, args.unique, args.delimiter)
    except (OSError, UnicodeError):
        print('Unable to read UTF-8 input.', file=sys.stderr)
        return 2
    print(json.dumps([asdict(i) for i in issues], ensure_ascii=False))
    return 1 if issues else 0


if __name__ == '__main__':
    raise SystemExit(main())
