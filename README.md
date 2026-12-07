# OpenData Validator

Privacy-first, dependency-free Python toolkit for structured data validation. MIT licensed. Development preview 0.1.0; not published on PyPI.

## Quick start
Python 3.10+.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
opendata-validator examples/sample.csv --required id --unique id
```

Validates CPF and numeric CNPJ check digits (not identity or existence), CEP syntax, and CSV required fields, duplicate nonempty keys and record width. Alphanumeric CNPJ is not yet supported. CSV reports row numbers and configured column names, not cell values; data is processed locally. Unique values are held in memory. Use synthetic data only in public issues and examples.

[Português](docs/README.pt-BR.md) | [Contributing](CONTRIBUTING.md) | [Security](SECURITY.md)

## Roadmap
- 0.1: Python core and CLI, CSV, testing
- 0.2: JSON, hardened XML, report formats and alphanumeric CNPJ
- 0.3: JavaScript library
- 0.4: browser-local demo and distribution
- 1.0: compatibility and security review
