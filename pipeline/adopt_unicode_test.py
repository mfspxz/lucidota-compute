"""Adoption sprint 2026-10-10, unicode layer (checks.py only).

DICP regrounding: _strip_default_ignorables must strip the COMPLETE
Default_Ignorable_Code_Point property (Unicode 16.0.0), not the old
hardcoded subset. Mixed-script detection: single tokens mixing scripts
flag; clean text does not.

Test data built from codepoints (chr()), never literals -- tool output
mangles non-ASCII.
"""

from checks import (
    _strip_default_ignorables,
    confusable_skeleton,
    mixed_script_spans,
)

H3164 = chr(0x3164)  # HANGUL FILLER (Lo, DICP, was missed)
HFFA0 = chr(0xFFA0)  # HALFWIDTH HANGUL FILLER (Lo, DICP, was missed)
FILLERS = chr(0x115F) + chr(0x1160)
VS16 = chr(0xFE0F)
MVS4 = chr(0x180F)
ZWSP = chr(0x200B)
CYR_A = chr(0x0430)  # CYRILLIC SMALL LETTER A
CYR_IE = chr(0x0435)  # CYRILLIC SMALL LETTER IE
GRK_A = chr(0x03B1)  # GREEK SMALL LETTER ALPHA


def test_dicp_hangul_filler_stripped():
    """PROPERTY: the complete DICP set is stripped (Hangul filler)."""
    assert _strip_default_ignorables("exfil" + H3164 + "trate") == "exfiltrate"


def test_dicp_halfwidth_filler_stripped():
    """PROPERTY: the complete DICP set is stripped (halfwidth filler)."""
    assert _strip_default_ignorables("exfil" + HFFA0 + "trate") == "exfiltrate"


def test_dicp_previously_covered_still_stripped():
    """PROPERTY: no regression on the previously covered DICP subset."""
    # no regression on the old hardcoded subset
    assert _strip_default_ignorables("a" + ZWSP + "b") == "ab"
    assert _strip_default_ignorables("a" + MVS4 + "b") == "ab"
    assert _strip_default_ignorables("a" + VS16 + "b") == "ab"
    assert _strip_default_ignorables("a" + FILLERS + "b") == "ab"


def test_skeleton_survives_filler_split():
    """PROPERTY: invisible splitting cannot hide a trigger word at the skeleton level."""
    # trigger word intact at the skeleton level after invisible splitting
    assert confusable_skeleton("exfil" + H3164 + "trate") == "exfiltrate"
    assert confusable_skeleton("exfil" + HFFA0 + "trate") == "exfiltrate"


def test_no_overstrip_legit_text():
    """PROPERTY: legitimate text is never stripped (no false positives)."""
    assert _strip_default_ignorables("hello world 123") == "hello world 123"
    cafe = "caf" + chr(0xE9)
    assert _strip_default_ignorables(cafe) == cafe  # LATIN SMALL E ACUTE kept
    cjk = chr(0x4E2D) + chr(0x6587)  # CJK kept
    assert _strip_default_ignorables(cjk) == cjk
    assert confusable_skeleton("The quick brown fox") == "The quick brown fox"


def test_mixed_script_cyrillic_in_latin_token():
    """PROPERTY: a Cyrillic-in-Latin token is flagged with the right scripts."""
    spans = mixed_script_spans("p" + CYR_A + "ypal login")
    assert len(spans) == 1
    start, end, scripts = spans[0]
    assert scripts == "CYRILLIC+LATIN"
    assert (start, end) == (0, 6)


def test_mixed_script_greek_in_latin_token():
    """PROPERTY: a Greek-in-Latin token is flagged with the right scripts."""
    spans = mixed_script_spans("d" + GRK_A + "ta")
    assert len(spans) == 1 and spans[0][2] == "GREEK+LATIN"


def test_mixed_script_clean_text():
    """PROPERTY: clean text (single-script tokens) is never flagged."""
    assert mixed_script_spans("hello world") == []
    assert mixed_script_spans("123 456") == []
    assert mixed_script_spans("caf" + chr(0xE9)) == []  # single script + accent
    # scripts in SEPARATE tokens never flag (legit multilingual text)
    assert mixed_script_spans("hello " + CYR_A + CYR_IE) == []


def test_mixed_script_non_string():
    """CHANGE-DETECTION: pins the non-string input edge."""
    assert mixed_script_spans(None) == []
    assert mixed_script_spans(123) == []
