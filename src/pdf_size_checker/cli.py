import argparse
import json
import sys

from . import COMPRESS_URL, __version__, check_pdf, format_size


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="pdf-size-checker",
        description="Does your PDF fit the upload limit?",
        epilog="Exit codes: 0 fits, 1 too big, 2 something went wrong. "
        f"Too big? Compress it in your browser, without uploading the file: {COMPRESS_URL}",
    )
    p.add_argument("file", help="path to the PDF")
    p.add_argument("limit", help="100kb, 200kb, 1mb, 2mb, 5mb, or your own, like 350kb or 1.5mb")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.add_argument("-v", "--version", action="version", version=__version__)
    a = p.parse_args(argv)
    try:
        r = check_pdf(a.file, a.limit)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, indent=2))
        return 0 if r["fits"] else 1
    print(f"File:   {r['file']}")
    print(f"Size:   {format_size(r['bytes'])} ({r['bytes']} bytes)")
    print(f"Pages:  {'could not read' if r['pages'] is None else r['pages']}")
    print(f"Limit:  {format_size(r['limit'])}")
    if r["fits"]:
        print(f"Result: FITS, {format_size(r['limit'] - r['bytes'])} to spare")
        return 0
    print(f"Result: TOO BIG by {format_size(r['bytes'] - r['limit'])}")
    print(f"\nCompress it in your browser, without uploading the file:\n{COMPRESS_URL}")
    print("Note: compressed pages become pictures, so text can no longer be selected.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
