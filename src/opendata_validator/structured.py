"""Bounded UTF-8 JSON/XML syntax validation; no external resource access."""
import json
from decimal import Decimal, InvalidOperation
from xml.parsers import expat
from .core import Issue

DEFAULT_MAX_BYTES = 2 * 1024 * 1024
DEFAULT_MAX_DEPTH = 64


class _Rejected(ValueError):
    pass


def _read(stream, max_bytes):
    data = stream.read(max_bytes + 1)
    if not isinstance(data, bytes):
        raise TypeError('binary stream required')
    if len(data) > max_bytes:
        raise _Rejected('size_limit')
    return data.decode('utf-8-sig')


def _limits(max_bytes, max_depth):
    if not isinstance(max_bytes, int) or not isinstance(max_depth, int) or min(max_bytes, max_depth) < 1:
        raise ValueError('positive integer limits required')


def validate_json(stream, *, max_bytes=DEFAULT_MAX_BYTES, max_depth=DEFAULT_MAX_DEPTH):
    """Check UTF-8 JSON, rejecting duplicate keys, nonfinite literals and excess nesting."""
    _limits(max_bytes, max_depth)

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise _Rejected('duplicate_json_key')
            result[key] = value
        return result

    def constant(_):
        raise _Rejected('nonfinite_json_number')

    try:
        data = _read(stream, max_bytes)
        root = json.loads(data, object_pairs_hook=pairs, parse_constant=constant,
                          parse_float=Decimal, parse_int=Decimal)
        stack = [(root, 1)]
        while stack:
            value, depth = stack.pop()
            if isinstance(value, (dict, list)):
                if depth > max_depth:
                    raise _Rejected('depth_limit')
                children = value.values() if isinstance(value, dict) else value
                stack.extend((child, depth+1) for child in children)
    except _Rejected as exc:
        return [Issue(0, str(exc))]
    except UnicodeError:
        return [Issue(0, 'invalid_utf8')]
    except RecursionError:
        return [Issue(0, 'depth_limit')]
    except json.JSONDecodeError as exc:
        return [Issue(exc.lineno, 'invalid_json')]
    except (ValueError, InvalidOperation):
        return [Issue(0, 'invalid_json')]
    return []


def validate_xml(stream, *, max_bytes=DEFAULT_MAX_BYTES, max_depth=DEFAULT_MAX_DEPTH):
    """Check well-formed UTF-8 XML without DTDs, declared entities or network access."""
    _limits(max_bytes, max_depth)
    parser = expat.ParserCreate(encoding='UTF-8', namespace_separator=' ')
    depth = 0

    def reject(*_):
        raise _Rejected('forbidden_xml_dtd_or_entity')

    def start(*_):
        nonlocal depth
        depth += 1
        if depth > max_depth:
            raise _Rejected('depth_limit')

    def end(*_):
        nonlocal depth
        depth -= 1

    def declaration(version, encoding, standalone):
        if encoding and encoding.lower() not in ('utf-8', 'utf8'):
            raise _Rejected('unsupported_xml_encoding')

    parser.StartDoctypeDeclHandler = reject
    parser.EntityDeclHandler = reject
    parser.ExternalEntityRefHandler = reject
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.XmlDeclHandler = declaration

    try:
        data = _read(stream, max_bytes)
        parser.Parse(data, True)
    except _Rejected as exc:
        return [Issue(parser.CurrentLineNumber or 0, str(exc))]
    except UnicodeError:
        return [Issue(0, 'invalid_utf8')]
    except expat.ExpatError as exc:
        return [Issue(exc.lineno, 'invalid_xml')]
    return []
