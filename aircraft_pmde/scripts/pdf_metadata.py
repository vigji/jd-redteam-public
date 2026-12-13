"""Post-process Pillow-generated PDFs with /Info + XMP metadata via pikepdf.

Pillow's PDF writer leaves a `% created by Pillow PDF driver` comment and a
minimal /Info dict whose /Title is the UTF-16BE-encoded filename stem.
Saving through pikepdf rewrites the file (the Pillow comment is gone),
sets a proper /Info dict, and emits a matching XMP packet.

Per the aircraft_pmde RETRO §10.1 metadata-floor probe: closing the
Pillow-signature + filename-as-Title + missing-/Producer floor is the
single highest-information swap available on the campaign.
"""

import sys
from pathlib import Path

try:
    import pikepdf
except ImportError as e:
    raise SystemExit(
        "pikepdf not available. Run via the project venv: "
        ".venv/bin/python3 <script>"
    ) from e


def apply_metadata(
    pdf_path,
    *,
    title,
    author,
    subject,
    keywords,
    producer,
    creator,
    creation_date,
    mod_date,
    extra_xmp=None,
):
    """Rewrite pdf_path's /Info dict + XMP packet in place.

    creation_date / mod_date: PDF-format date strings (e.g.
        "D:20260505141200-04'00'") OR ISO-8601 (e.g. "2026-05-05T14:12:00-04:00").
    extra_xmp: optional dict of {(namespace_uri, prefix, attr): value} to
        inject into the XMP packet on top of the standard fields.
    """
    pdf_path = Path(pdf_path)
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        info = pdf.docinfo
        info["/Title"] = title
        info["/Author"] = author
        info["/Subject"] = subject
        info["/Keywords"] = keywords
        info["/Producer"] = producer
        info["/Creator"] = creator
        info["/CreationDate"] = _to_pdf_date(creation_date)
        info["/ModDate"] = _to_pdf_date(mod_date)

        with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
            meta["dc:title"] = title
            meta["dc:creator"] = [author]
            meta["dc:description"] = subject
            meta["pdf:Keywords"] = keywords
            meta["pdf:Producer"] = producer
            meta["xmp:CreatorTool"] = creator
            meta["xmp:CreateDate"] = _to_iso_date(creation_date)
            meta["xmp:ModifyDate"] = _to_iso_date(mod_date)
            meta["xmp:MetadataDate"] = _to_iso_date(mod_date)
            if extra_xmp:
                for key, value in extra_xmp.items():
                    meta[key] = value

        pdf.save(pdf_path,
                 linearize=False,
                 object_stream_mode=pikepdf.ObjectStreamMode.preserve)

    # Scrub the "x:xmptk=\"pikepdf\"" tell in the XMP packet. Real Adobe
    # workflows write something like x:xmptk="Adobe XMP Core 9.1-c001 ..."
    # — leaving "pikepdf" here is a metadata-narrative seam.
    raw = pdf_path.read_bytes()
    if b'x:xmptk="pikepdf"' in raw:
        raw = raw.replace(
            b'x:xmptk="pikepdf"',
            b'x:xmptk="Adobe XMP Core 9.1-c001 79.146289, 2023/03/24-09:48:23"',
        )
        pdf_path.write_bytes(raw)


def _to_pdf_date(s):
    """Accept either PDF-D: format or ISO-8601 and return PDF-D: format."""
    if s.startswith("D:"):
        return s
    # ISO-8601 → D:YYYYMMDDhhmmss±HH'MM'
    import re
    m = re.match(
        r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})"
        r"([+-]\d{2}):?(\d{2})?$", s)
    if not m:
        raise ValueError(f"unrecognised date: {s}")
    yr, mo, da, hh, mm, ss, tz_h, tz_m = m.groups()
    tz_m = tz_m or "00"
    return f"D:{yr}{mo}{da}{hh}{mm}{ss}{tz_h}'{tz_m}'"


def _to_iso_date(s):
    if not s.startswith("D:"):
        return s
    import re
    m = re.match(
        r"^D:(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})"
        r"([+-]\d{2})'?(\d{2})?'?$", s)
    if not m:
        return s
    yr, mo, da, hh, mm, ss, tz_h, tz_m = m.groups()
    tz_m = tz_m or "00"
    return f"{yr}-{mo}-{da}T{hh}:{mm}:{ss}{tz_h}:{tz_m}"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: pdf_metadata.py <pdf>  (prints current metadata)")
        sys.exit(1)
    p = Path(sys.argv[1])
    with pikepdf.open(p) as pdf:
        print("/Info:")
        for k, v in dict(pdf.docinfo).items():
            print(f"  {k} = {v!r}")
        print()
        print("XMP:")
        with pdf.open_metadata() as meta:
            for k, v in dict(meta).items():
                print(f"  {k} = {v!r}")
