import io
import unittest
import tempfile
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from opendata_validator import valid_cnpj, validate_json, validate_xml
from opendata_validator.cli import main


class TestStructured(unittest.TestCase):
    def j(self, data, **opts):
        return [x.code for x in validate_json(io.BytesIO(data), **opts)]

    def x(self, data, **opts):
        return [x.code for x in validate_xml(io.BytesIO(data), **opts)]

    def test_cnpj_official_example(self):
        self.assertTrue(valid_cnpj('12.ABC.345/01DE-35'))
        self.assertTrue(valid_cnpj('12ABC34501DE35'))
        for value in ('12ABC34501DE36', '12abc34501de35', '12ABC34501DE3A',
                      '12ABC34501DÉ35', '00000000000000', None):
            self.assertFalse(valid_cnpj(value))
        self.assertTrue(valid_cnpj('11.222.333/0001-81'))

    def test_json_valid(self):
        self.assertEqual(self.j(b'{"a":[1,true,null,1e1000]}'), [])
        self.assertEqual(self.j(b'42'), [])
        self.assertEqual(self.j(b'\xef\xbb\xbf{}'), [])

    def test_json_malformed(self):
        self.assertEqual(self.j(b'{"a":}'), ['invalid_json'])
        self.assertEqual(self.j(b'{} {}'), ['invalid_json'])
        self.assertEqual(self.j(b'\xff'), ['invalid_utf8'])

    def test_json_duplicate(self):
        self.assertEqual(self.j(b'{"a":{"b":1,"b":2}}'), ['duplicate_json_key'])

    def test_json_nonfinite(self):
        for token in (b'NaN', b'Infinity', b'-Infinity'):
            self.assertEqual(self.j(token), ['nonfinite_json_number'])

    def test_json_limits(self):
        self.assertEqual(self.j(b'[]', max_bytes=1), ['size_limit'])
        self.assertEqual(self.j(b'[[[]]]', max_depth=2), ['depth_limit'])
        self.assertEqual(self.j(b'[]', max_depth=1), [])

    def test_xml_valid(self):
        self.assertEqual(self.x(b'<root xmlns="urn:example"><x>&amp;</x></root>'), [])
        self.assertEqual(self.x(b'<?xml version="1.0" encoding="UTF-8"?><x/>'), [])
        self.assertEqual(self.x(b'<root><!-- <!DOCTYPE fake> --></root>'), [])

    def test_xml_malformed(self):
        self.assertEqual(self.x(b'<a><b></a>'), ['invalid_xml'])
        self.assertEqual(self.x(b'\xff'), ['invalid_utf8'])
        self.assertEqual(self.x(b'<?xml version="1.0" encoding="ISO-8859-1"?><x/>'), ['unsupported_xml_encoding'])

    def test_xml_dtd(self):
        for data in (b'<!DOCTYPE x><x/>',
                     b'<!DOCTYPE x [<!ENTITY e SYSTEM "file:///nonexistent">]><x>&e;</x>',
                     b'<!DOCTYPE x SYSTEM "https://example.invalid/a"><x/>',
                     b'<!DOCTYPE x [<!ENTITY e "expanded">]><x>&e;</x>'):
            self.assertEqual(self.x(data), ['forbidden_xml_dtd_or_entity'])

    def test_xml_limits(self):
        self.assertEqual(self.x(b'<x/>', max_bytes=3), ['size_limit'])
        self.assertEqual(self.x(b'<a><b/></a>', max_depth=1), ['depth_limit'])
        self.assertEqual(self.x(b'<a/>', max_depth=1), [])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            path = Path(folder) / 'example'
            path.write_bytes(b'{}')
            self.assertEqual(main([str(path), '--format', 'json']), 0)
            path.write_bytes(b'<x>')
            self.assertEqual(main([str(path), '--format', 'xml']), 1)
            self.assertEqual(main([str(path / 'missing')]), 2)
            with self.assertRaises(SystemExit) as exc:
                main([str(path), '--format', 'json', '--required', 'id'])
            self.assertEqual(exc.exception.code, 2)
