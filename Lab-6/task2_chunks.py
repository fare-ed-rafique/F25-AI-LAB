"""Fixed-window and sentence-aware chunking with source character offsets."""

import re
from typing import Dict, List, Tuple


Span = Tuple[int, int]


def word_spans(text: str) -> List[Span]:
    return [(match.start(), match.end()) for match in re.finditer(r"\S+", text)]


def windows(
    text: str, size: int = 40, overlap: int = 10, offset: int = 0
) -> List[Span]:
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require size > 0 and 0 <= overlap < size")
    spans = word_spans(text)
    result = []
    step = size - overlap
    for start_index in range(0, len(spans), step):
        end_index = min(start_index + size, len(spans))
        result.append(
            (offset + spans[start_index][0], offset + spans[end_index - 1][1])
        )
        if end_index == len(spans):
            break
    return result


def sentence_chunks(text: str, size: int = 40) -> List[Span]:
    if size <= 0:
        raise ValueError("size must be positive")
    if not text:
        return []

    cuts = [0]
    cuts.extend(match.end() for match in re.finditer(r"[.!?]\s+", text))
    cuts.append(len(text))
    output = []
    pending = None
    pending_words = 0

    for start, end in zip(cuts, cuts[1:]):
        segment = text[start:end]
        segment_spans = word_spans(segment)
        word_count = len(segment_spans)
        if word_count == 0:
            continue
        segment_start = start + segment_spans[0][0]
        segment_end = start + segment_spans[-1][1]

        if word_count > size:
            if pending is not None:
                output.append(pending)
            output.extend(windows(segment, size=size, overlap=0, offset=start))
            pending = None
            pending_words = 0
        elif pending is not None and pending_words + word_count <= size:
            pending = (pending[0], segment_end)
            pending_words += word_count
        else:
            if pending is not None:
                output.append(pending)
            pending = (segment_start, segment_end)
            pending_words = word_count

    if pending is not None:
        output.append(pending)
    return output


def make_chunks(
    documents: Dict[str, str], strategy: str, size: int = 40
) -> List[dict]:
    if strategy not in {"0", "10", "sentence"}:
        raise ValueError("strategy must be '0', '10', or 'sentence'")
    if size <= 0:
        raise ValueError("size must be positive")
    chunks = []
    for document_id, text in documents.items():
        if strategy == "sentence":
            spans = sentence_chunks(text, size)
        else:
            spans = windows(text, size, int(strategy))
        for chunk_number, (start, end) in enumerate(spans):
            chunks.append(
                {
                    "id": "{}:{}".format(document_id, chunk_number),
                    "doc": document_id,
                    "source": "{}.txt".format(document_id),
                    "start": start,
                    "end": end,
                    "text": text[start:end],
                }
            )
    return chunks
