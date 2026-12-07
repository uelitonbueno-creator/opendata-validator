import argparse
import json
import sys
from dataclasses import asdict
from .core import validate_csv
from .structured import validate_json, validate_xml


def main(argv=None):
    parser = argparse.ArgumentParser(description='Validate local UTF-8 CSV, JSON or XML')
    parser.add_argument('file')
    parser.add_argument('--format', choices=('csv', 'json', 'xml'), default='csv')
    parser.add_argument('--required', action='append', default=[])
    parser.add_argument('--unique', action='append', default=[])
    parser.add_argument('--delimiter', default=',')
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1 or args.delimiter in '\r\n':
        parser.error('delimiter must be one non-newline character')
    if args.format != 'csv' and (args.required or args.unique or args.delimiter != ','):
        parser.error('CSV-only options require --format csv')
    try:
        if args.format == 'csv':
            with open(args.file, encoding='utf-8-sig', newline='') as stream:
                issues = validate_csv(stream, args.required, args.unique, args.delimiter)
        else:
            with open(args.file, 'rb') as stream:
                issues = (validate_json if args.format == 'json' else validate_xml)(stream)
    except (OSError, UnicodeError):
        print('Unable to read UTF-8 input.', file=sys.stderr)
        return 2
    print(json.dumps([asdict(i) for i in issues], ensure_ascii=False))
    return 1 if issues else 0


if __name__ == '__main__':
    raise SystemExit(main())
