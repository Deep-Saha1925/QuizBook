SEPARATORS = ["\n\n", "\n", ". ", " "]


def _merge(pieces: list[str], sep: str, chunk_size: int) -> list[str]:
    """Greedily join small pieces back together, up to chunk_size."""
    chunks: list[str] = []
    current = ""
    for piece in pieces:
        candidate = piece if not current else current + sep + piece
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = piece
    if current:
        chunks.append(current)
    return chunks


def split_recursive(
    text: str, chunk_size: int, separators: list[str] = SEPARATORS
) -> list[str]:
    """Split on the biggest natural boundary first, then smaller ones."""
    text = text.strip()
    if len(text) <= chunk_size:
        return [text] if text else []

    for i, sep in enumerate(separators):
        if sep in text:
            pieces: list[str] = []
            for part in text.split(sep):
                if part.strip():
                    pieces.extend(split_recursive(part, chunk_size, separators[i + 1 :]))
            return _merge(pieces, sep, chunk_size)

    # No separator found: cut blindly as a last resort
    return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]


def add_overlap(chunks: list[str], overlap: int) -> list[str]:
    """Prefix each chunk with the tail of the previous one (cut at a word start)."""
    if overlap <= 0 or len(chunks) < 2:
        return chunks
    result = [chunks[0]]
    for prev, cur in zip(chunks, chunks[1:]):
        tail = prev[-overlap:]
        space = tail.find(" ")
        if space != -1:
            tail = tail[space + 1 :]
        result.append(f"{tail} {cur}")
    return result


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    return add_overlap(split_recursive(text, chunk_size), overlap)