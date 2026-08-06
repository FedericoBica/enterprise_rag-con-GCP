from typing import List
import logfire


def chunk_text(
    text: str,
    chunk_size: int = 1500,
    chunk_overlap: int = 200,
) -> List[str]:
    """
    Divide texto por párrafos y garantiza que ningún chunk
    supere chunk_size caracteres.

    Los párrafos demasiado grandes se dividen en fragmentos
    con solapamiento.
    """
    with logfire.span(
        "✂️ Text Chunking",
        text_length=len(text),
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    ):
        text = text.strip()

        if not text:
            return []

        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than 0")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be >= 0 and smaller than chunk_size"
            )

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        chunks: List[str] = []
        current_parts: List[str] = []
        current_length = 0

        def append_large_paragraph(paragraph: str) -> None:
            step = chunk_size - chunk_overlap

            for start in range(0, len(paragraph), step):
                piece = paragraph[start : start + chunk_size].strip()

                if piece:
                    chunks.append(piece)

                if start + chunk_size >= len(paragraph):
                    break

        for paragraph in paragraphs:
            # El párrafo individual ya supera el máximo.
            if len(paragraph) > chunk_size:
                if current_parts:
                    chunks.append("\n\n".join(current_parts))
                    current_parts = []
                    current_length = 0

                append_large_paragraph(paragraph)
                continue

            separator_length = 2 if current_parts else 0
            projected_length = (
                current_length + separator_length + len(paragraph)
            )

            if projected_length <= chunk_size:
                current_parts.append(paragraph)
                current_length = projected_length
            else:
                if current_parts:
                    chunks.append("\n\n".join(current_parts))

                current_parts = [paragraph]
                current_length = len(paragraph)

        if current_parts:
            chunks.append("\n\n".join(current_parts))

        valid_chunks = [
            chunk.strip()
            for chunk in chunks
            if chunk.strip()
        ]

        max_chunk_length = max(
            (len(chunk) for chunk in valid_chunks),
            default=0,
        )

        logfire.info(
            "✅ Text chunking completed",
            chunk_count=len(valid_chunks),
            max_chunk_length=max_chunk_length,
        )

        return valid_chunks