from mcindic.clean import CleanConfig, CleanStats, clean_article, clean_synthetic, normalize
from mcindic.text import aksharas, conjuncts, stem_suffix, word_script, words


def test_words_keep_marks_and_drop_digits():
    assert words("नमस्ते दुनिया। 123 hello, don't") == ["नमस्ते", "दुनिया", "hello", "don't"]
    assert words("తెలుగు భాష") == ["తెలుగు", "భాష"]


def test_aksharas_and_conjuncts():
    assert aksharas("क्षत्रिय") == ["क्ष", "त्रि", "य"]
    assert aksharas("విద్యార్థి") == ["వి", "ద్యా", "ర్థి"]
    assert conjuncts("महाराष्ट्र") == ["ष्ट्र"]
    assert conjuncts("తెలుగు") == []
    assert len(aksharas("walked")) == 6


def test_scripts_and_stems():
    assert word_script("हिन्दी") == "Devanagari"
    assert word_script("తెలుగు") == "Telugu"
    assert word_script("film") == "Latin"
    assert stem_suffix("walked") == ("walk", "ed")
    assert stem_suffix("लड़कों")[1] != ""


def test_normalize_rules():
    t = normalize("See https://x.org now!!!! ​ok�\n== Heading ==\n“quote”")
    assert "http" not in t and "!!!!" not in t and "�" not in t and "​" not in t
    assert "Heading" not in t and '"quote"' in t


def test_clean_article_drops_stubs_and_foreign_lines():
    cfg = CleanConfig(min_line_words=3, min_script_share=0.5, min_article_words=6)
    st = CleanStats()
    good = "यह एक लंबी पंक्ति है जिसमें कई शब्द हैं\nThis line is English only here\nयह एक लंबी पंक्ति है जिसमें कई शब्द हैं"
    out = clean_article(good, "hi", cfg, st)
    assert out is not None and "English" not in out and out.count("\n") == 0  # dup removed
    assert st.dropped["R6_script"] == 1 and st.dropped["R7_dup"] == 1
    assert clean_article("गाँव एक छोटा गाँव है", "hi", cfg) is None  # stub


def test_clean_synthetic_dedupes_across_corpus():
    cfg = CleanConfig()
    out = clean_synthetic(["एक दो तीन चार", "एक दो तीन चार", "दो"], "hi", cfg)
    assert out == ["एक दो तीन चार"]
