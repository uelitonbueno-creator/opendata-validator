"""Local identifier syntax and CSV validation."""
import csv
import re
from dataclasses import dataclass
from typing import Iterable, TextIO


def _digits(value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        return None
    return re.sub(r'[^0-9]', '', value)


def _digit(value, weights):
    rest = sum(int(c)*w for c,w in zip(value, weights)) % 11
    return 0 if rest < 2 else 11-rest


def valid_cpf(value):
    s = _digits(value, r'(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})')
    if not s or len(set(s)) == 1:
        return False
    return s[-2:] == f'{_digit(s[:9], range(10,1,-1))}{_digit(s[:10], range(11,1,-1))}'


def valid_cnpj(value):
    """Validate numeric or uppercase alphanumeric CNPJ check digits."""
    if not isinstance(value, str) or not re.fullmatch(
        r'(?:[A-Z0-9]{12}[0-9]{2}|[A-Z0-9]{2}\.[A-Z0-9]{3}\.[A-Z0-9]{3}/[A-Z0-9]{4}-[0-9]{2})', value
    ):
        return False
    s = re.sub(r'[./-]', '', value)
    if len(set(s)) == 1 or s[:12] == '000000000000':
        return False

    def dv(chars, weights):
        rest = sum((ord(c)-48)*w for c,w in zip(chars, weights)) % 11
        return 0 if rest < 2 else 11-rest

    a = dv(s[:12], (5,4,3,2,9,8,7,6,5,4,3,2))
    b = dv(s[:12] + str(a), (6,5,4,3,2,9,8,7,6,5,4,3,2))
    return s[-2:] == f'{a}{b}'


def valid_cep(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[0-9]{5}-?[0-9]{3}', value))


@dataclass(frozen=True)
class Issue:
    row: int
    code: str
    column: str = ''


def validate_csv(stream: TextIO, required: Iterable[str] = (), unique: Iterable[str] = (), delimiter=',') -> list[Issue]:
    required, unique = tuple(dict.fromkeys(required)), tuple(dict.fromkeys(unique))
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    issues = []
    try:
        headers = next(reader, None)
        if not headers:
            return [Issue(1, 'missing_header')]
        if any(not h.strip() for h in headers):
            return [Issue(1, 'blank_header')]
        if len(set(headers)) != len(headers):
            return [Issue(1, 'duplicate_header')]
        for col in dict.fromkeys((*required, *unique)):
            if col not in headers:
                issues.append(Issue(1, 'missing_column', col))
        if issues:
            return issues
        indexes = {h:i for i,h in enumerate(headers)}
        seen = {h:set() for h in unique}
        for row in reader:
            line = reader.line_num
            if len(row) != len(headers):
                issues.append(Issue(line, 'row_width'))
                continue
            for col in required:
                if not row[indexes[col]].strip():
                    issues.append(Issue(line, 'required_empty', col))
            for col in unique:
                value = row[indexes[col]].strip()
                if not value:
                    continue
                if value in seen[col]:
                    issues.append(Issue(line, 'duplicate_value', col))
                seen[col].add(value)
    except csv.Error:
        issues.append(Issue(reader.line_num or 1, 'invalid_csv'))
    return issues
