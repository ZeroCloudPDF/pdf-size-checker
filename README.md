# pdf-size-checker

Have you ever filled a long online form and then got stuck at the last step because your PDF was too big? This small tool tells you before you upload. Give it your PDF and the limit, and it says whether the file fits.

It reads the file on your own computer and makes no network calls.

## Install

```
pip install pdf-size-checker
```

You need Python 3.9 or newer. It has no other dependencies. The package is on [PyPI](https://pypi.org/project/pdf-size-checker/).

## Use

```
pdf-size-checker certificate.pdf 200kb
```

```
File:   certificate.pdf
Size:   302.5 KB (309777 bytes)
Pages:  3
Limit:  200.0 KB
Result: TOO BIG by 102.5 KB

Compress it in your browser, without uploading the file:
https://zerocloudpdf.com/compress-pdf
Note: compressed pages become pictures, so text can no longer be selected.
```

The limit can be `100kb`, `200kb`, `1mb`, `2mb`, `5mb` or your own, like `350kb` or `1.5mb`. Add `--json` if another program will read the result.

| Exit code | Meaning |
|---|---|
| 0 | The file fits |
| 1 | The file is too big |
| 2 | Something went wrong, like a missing file |

## Use it in your code

```python
from pdf_size_checker import check_pdf

result = check_pdf("certificate.pdf", "200kb")
print(result["fits"], result["bytes"], result["pages"])
```

## Good to know

- 1 KB is counted as 1024 bytes and 1 MB as 1024 KB. Some portals count 1 KB as 1000 bytes, so stay a little under the limit to be safe.
- The page count is read only when the file makes it clear. For password protected and some unusual files it says "could not read" and never guesses.
- This tool only checks the size. It does not compress or change your file.

## Who makes this

Najmi Automations, Mumbai, the maker of [ZeroCloudPDF](https://zerocloudpdf.com), free PDF tools that work in your browser without uploading your file.

Questions or problems: hello@zerocloudpdf.com

## Licence

MIT
