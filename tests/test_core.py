import io
import unittest
from opendata_validator import valid_cpf, valid_cnpj, valid_cep, validate_csv

class TestCore(unittest.TestCase):
    def test_cpf(self):
        self.assertTrue(valid_cpf('529.982.247-25'))
        self.assertTrue(valid_cpf('52998224725'))
        for val in ('52998224726','00000000000','a52998224725',None,52998224725):
            self.assertFalse(valid_cpf(val))
    def test_cnpj(self):
        self.assertTrue(valid_cnpj('11.222.333/0001-81'))
        self.assertTrue(valid_cnpj('11222333000181'))
        for val in ('11222333000182','00000000000000','AB123456789012',None):
            self.assertFalse(valid_cnpj(val))
    def test_cep(self):
        self.assertTrue(valid_cep('01234-567'))
        self.assertTrue(valid_cep('01234567'))
        self.assertFalse(valid_cep('１２３４５６７８'))
        self.assertFalse(valid_cep('1234-567'))
    def check(self, data, required=(), unique=()):
        return [(i.row,i.code,i.column) for i in validate_csv(io.StringIO(data),required,unique)]
    def test_clean(self):
        self.assertEqual(self.check('id,name\n1,A\n2,B\n',['id'],['id']),[])
    def test_errors(self):
        self.assertEqual(self.check('id,name\n1,A\n1,B\n,C\n3\n',['id'],['id']),[(3,'duplicate_value','id'),(4,'required_empty','id'),(5,'row_width','')])
    def test_headers(self):
        self.assertEqual(self.check('id,id\n'),[(1,'duplicate_header','')])
        self.assertEqual(self.check('id\n',['name']),[(1,'missing_column','name')])
        self.assertEqual(self.check(''),[(1,'missing_header','')])
        self.assertEqual(self.check('id,\n'),[(1,'blank_header','')])
    def test_malformed(self):
        self.assertEqual(self.check('id\n"unclosed\n'),[(2,'invalid_csv','')])
    def test_multiline(self):
        self.assertEqual(self.check('id,name\n1,"A\nB"\n1,C\n',unique=['id']),[(4,'duplicate_value','id')])
    def test_semicolon(self):
        self.assertEqual(validate_csv(io.StringIO('id;name\n1;A\n'),['id'],delimiter=';'),[])
