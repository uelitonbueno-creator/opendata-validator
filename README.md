# OpenData Validator

Privacy-first, dependency-free Python toolkit for structured data validation. MIT licensed. Development preview 0.2.0; not published on PyPI.

## Quick start
Python 3.10+.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
opendata-validator examples/sample.csv --required id --unique id
```

Validates CPF and numeric and uppercase alphanumeric CNPJ check digits (not identity or existence), CEP syntax, and CSV required fields, duplicate nonempty keys and record width. CSV reports row numbers and configured column names, not cell values; data is processed locally. Unique values are held in memory. Use synthetic data only in public issues and examples.

[Português](docs/README.pt-BR.md) | [Contributing](CONTRIBUTING.md) | [Security](SECURITY.md)

## JSON and XML

```sh
opendata-validator examples/sample.json --format json
opendata-validator examples/sample.xml --format xml
```

Python API: `validate_json(binary_stream)` and `validate_xml(binary_stream)`.
Defaults: 2 MiB input and 64 nested containers/elements; optional positive integer keyword limits.
JSON rejects duplicate keys and nonfinite literals; XML rejects DTDs, declared entities and non-UTF-8 encodings.
These are syntax and safety-policy checks, not JSON Schema or XSD validation. Diagnostic row 0 means location unavailable; no raw input values are reported.
CLI exits 0 on success, 1 on diagnostics and 2 on input/usage errors.

CNPJ algorithm: [Receita Federal technical documentation](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/documentos-tecnicos/cnpj). The validator checks format and check digits only, not issuance or registration.

## Roadmap
- 0.1: Python core and CLI, CSV, testing
- 0.2: JSON and hardened XML syntax, JSON diagnostics and alphanumeric CNPJ
- 0.3: JavaScript library
- 0.4: browser-local demo and distribution
- 1.0: compatibility and security review
