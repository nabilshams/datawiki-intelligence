def chunk_markdown(content: str, *, maximum_characters: int = 1600) -> list[str]:
    if maximum_characters < 200:
        raise ValueError("maximum chunk size must be at least 200 characters")
    if len(content) <= maximum_characters:
        return [content]

    paragraphs = [paragraph.strip() for paragraph in content.split("\n\n") if paragraph.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_length = 0
    for paragraph in paragraphs:
        pieces = _split_long_paragraph(paragraph, maximum_characters)
        for piece in pieces:
            separator_length = 2 if current else 0
            if current and current_length + separator_length + len(piece) > maximum_characters:
                chunks.append("\n\n".join(current))
                current = []
                current_length = 0
            current.append(piece)
            current_length += (2 if len(current) > 1 else 0) + len(piece)
    if current:
        chunks.append("\n\n".join(current))
    return chunks or [""]


def _split_long_paragraph(paragraph: str, maximum_characters: int) -> list[str]:
    if len(paragraph) <= maximum_characters:
        return [paragraph]
    words = paragraph.split()
    pieces: list[str] = []
    current: list[str] = []
    length = 0
    for word in words:
        if len(word) > maximum_characters:
            if current:
                pieces.append(" ".join(current))
                current = []
                length = 0
            pieces.extend(
                word[index : index + maximum_characters]
                for index in range(0, len(word), maximum_characters)
            )
            continue
        additional = len(word) + (1 if current else 0)
        if current and length + additional > maximum_characters:
            pieces.append(" ".join(current))
            current = []
            length = 0
        current.append(word)
        length += len(word) + (1 if len(current) > 1 else 0)
    if current:
        pieces.append(" ".join(current))
    return pieces
