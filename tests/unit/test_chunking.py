from datawiki_intelligence.knowledge.chunking import chunk_markdown


def test_chunking_is_bounded_and_lossless_for_paragraphs() -> None:
    content = "\n\n".join(["alpha " * 40, "beta " * 40, "gamma " * 40])

    chunks = chunk_markdown(content, maximum_characters=250)

    assert len(chunks) == 3
    assert all(len(chunk) <= 250 for chunk in chunks)
    assert " ".join(" ".join(chunks).split()) == " ".join(content.split())


def test_chunking_splits_a_single_oversized_token() -> None:
    chunks = chunk_markdown("x" * 450, maximum_characters=200)

    assert [len(chunk) for chunk in chunks] == [200, 200, 50]
