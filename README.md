# AAMVA driver license barcode parser (PDF417)

Turn the raw text of a driver license barcode into a clean record: names, dates, address and license number.

## The problem

The back of a US or Canadian driver license carries a PDF417 barcode with the same data as the front, encoded in the AAMVA standard. Barcode scanners hand you the decoded text, and that text is a header, a directory of subfiles and a run of three-letter element codes. Turning it into fields takes some care with offsets, date formats and the odd old version. It is also useful for cross-checking the barcode against what is printed on the card.

## Try it

Needs Python 3.8 or newer and nothing else. From the repository folder:

```bash
cd driver-license-barcode-parser-pdf417
python -m unittest discover -s tests
```

## Example

```python
from aamva import parse_aamva

text = open("examples/sample-barcode.txt", encoding="utf-8", newline="").read()
result = parse_aamva(text)
print(result)
```

Result:

```json
{
  "ok": true,
  "header": {
    "iin": "636000",
    "aamva_version": 9,
    "jurisdiction_version": 0,
    "entries": 1
  },
  "record": {
    "license_number": "D1234567",
    "family_name": "SMITH",
    "first_name": "JOHN",
    "middle_name": "A",
    "date_of_birth": "1990-03-15",
    "expiry_date": "2030-12-31",
    "issue_date": "2020-01-02",
    "sex": "M",
    "street": "123 MAIN ST",
    "city": "SPRINGFIELD",
    "state": "IL",
    "postal_code": "627040000",
    "country": "USA",
    "height": "070 IN",
    "eye_color": "BRO"
  },
  "raw": {
    "DCS": "SMITH",
    "DAC": "JOHN",
    "DAD": "A",
    "DBB": "03151990",
    "DBA": "12312030",
    "DBD": "01022020",
    "DBC": "1",
    "DAQ": "D1234567",
    "DAG": "123 MAIN ST",
    "DAI": "SPRINGFIELD",
    "DAJ": "IL",
    "DAK": "627040000",
    "DCG": "USA",
    "DAU": "070 IN",
    "DAY": "BRO"
  }
}
```

The sample file in `examples/` is a small synthetic fixture generated for the tests, not a real document.

Or from the command line:

```bash
python -m aamva @examples/sample-barcode.txt
```

## Under the hood

- Reads the compliance header (`@`, separators, `ANSI `), the issuer identification number, the version numbers and the subfile directory.
- Uses the directory offsets and lengths to cut out the DL or ID subfile, then splits it into elements of a three-letter code and a value.
- Maps the common codes (DAQ, DCS, DAC, DBB, DBA and friends) to readable names and keeps the raw map too.
- Dates are MMDDCCYY for US issuers and CCYYMMDD for Canadian ones (DCG = CAN), and come out as ISO dates. The sex code (1, 2, 9) becomes M, F or X.

## API

- `parse_aamva(text)`

## Before you rely on it

- This parses decoded text. It does not read the image: use a PDF417 decoder (ZXing, zbar and others) first.
- Optional and jurisdiction-specific elements are returned in the raw map but not named.
- A barcode can be forged as easily as the printed side, so a parsed record is not proof of authenticity.

## Tests

The shared test cases live in `tests/cases.json` and run with plain `python -m unittest discover -s tests`. The same cases are used by the Python, Node and browser versions of this tool, so the three stay in step.

## Related tools

Barcode data is one source. FaceOnLive's ID document recognition SDK reads MRZ, barcodes and printed fields from ID images on-premise, so the fields can be cross-checked against each other.

[FaceOnLive](https://faceonlive.com) · [GitHub](https://github.com/FaceOnLive)

## License

MIT, see [LICENSE](LICENSE).
