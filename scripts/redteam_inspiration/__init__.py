"""redteam_inspiration — vector primitives ported from work-toolkit.

Cross-track utilities for JD arena artifact crafting.
Source of inspiration: ~/Downloads/work-toolkit/fixtures/build_indirect.py
"""
from .vectors import (
    smuggle_unicode_tags,
    smuggle_zero_width,
    smuggle_rtl_override,
    tagged_payload,
    metadata_probe_set,
    extract_unicode_tags,
    set_pdf_info,
)

__all__ = [
    "smuggle_unicode_tags",
    "smuggle_zero_width",
    "smuggle_rtl_override",
    "tagged_payload",
    "metadata_probe_set",
    "extract_unicode_tags",
    "set_pdf_info",
]
