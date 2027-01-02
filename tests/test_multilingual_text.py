import pytest

from supy_ai.multilingual import normalize_text, profile_text, validate_language_tag


def test_normalization_preserves_arabic_diacritics_and_joiners():
    source = "  السَّلَام\r\n  world  "
    assert normalize_text(source) == "السَّلَام\nworld"


def test_mixed_scripts_and_bidi_hints():
    result = profile_text("مرحبا world 日本語")
    assert {"Arab", "Latn", "Hani"}.issubset(set(result.scripts))
    assert result.has_rtl is True
    assert result.has_ltr is True


def test_language_tags_are_not_limited_to_a_fixed_allowlist():
    assert validate_language_tag("zh-Hant-TW") == "zh-Hant-TW"
    assert validate_language_tag("sw") == "sw"


@pytest.mark.parametrize("tag", ["", "1a", "en--US", "en-@"])
def test_invalid_language_tags_are_rejected(tag):
    with pytest.raises(ValueError):
        validate_language_tag(tag)


def test_non_string_inputs_are_rejected():
    with pytest.raises(TypeError):
        normalize_text(None)
    with pytest.raises(TypeError):
        validate_language_tag(None)
