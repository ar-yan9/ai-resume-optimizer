from app.text import adjacent_pairs, is_keyword, keyword_weights, normalize_token, tokenize


def test_tokenize_keeps_technical_punctuation():
    tokens = tokenize("Python, C++ and Node.js with c#.")
    assert "python" in tokens
    assert "c++" in tokens
    assert "node.js" in tokens
    assert "c#" in tokens


def test_aliases_are_fixed_and_limited():
    assert normalize_token("NodeJS") == "node.js"
    assert normalize_token("K8s") == "kubernetes"
    assert normalize_token("Golang") == "go"
    # Near-terms stay distinct on purpose.
    tokens = tokenize("java javascript")
    assert tokens == ["java", "javascript"]


def test_is_keyword_drops_stopwords_numbers_and_single_letters():
    assert is_keyword("python")
    assert not is_keyword("the")
    assert not is_keyword("2025")
    assert not is_keyword("a")


def test_keyword_weights_counts_repeats_and_ignores_filler():
    weights = keyword_weights("Python Python FastAPI and the team")
    assert weights["python"] == 2
    assert weights["fastapi"] == 1
    assert "the" not in weights
    assert "team" not in weights


def test_adjacent_pairs_need_two_keywords_in_order():
    pairs = adjacent_pairs(tokenize("machine learning with python"))
    assert "machine learning" in pairs
    assert "learning with" not in pairs
    assert "with python" not in pairs


def test_slash_and_symbols_stay_inside_one_token():
    tokens = tokenize("CI/CD, C++, Node.js")
    assert "ci/cd" in tokens
    assert "c++" in tokens
    assert "node.js" in tokens


def test_version_numbers_are_not_keywords():
    assert not is_keyword("3.5")
    assert not is_keyword("2025")
    assert is_keyword("python3")
