"""CLI loader for indexing internal canon PDFs into the ArXiv vector store."""

from __future__ import annotations

import argparse
import hashlib
import logging
from pathlib import Path
from typing import Iterator, List

from .smart_vector_store import ArxivSmartStore

LOGGER = logging.getLogger(__name__)


def _extract_text_from_pdf(pdf_path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(pdf_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return pdf_path.read_bytes().decode("latin-1", errors="ignore")


def _chunk_text(text: str, chunk_size: int, overlap: int) -> Iterator[str]:
    start = 0
    cleaned = " ".join(text.split())
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        yield cleaned[start:end]
        if end >= len(cleaned):
            break
        start = max(0, end - overlap)


def _build_documents(pdf_path: Path, chunks: List[str]) -> List[dict]:
    documents: List[dict] = []
    for index, chunk in enumerate(chunks):
        digest = hashlib.sha1(f"{pdf_path}:{index}".encode("utf-8")).hexdigest()
        documents.append(
            {
                "id": f"internal-{digest}",
                "title": pdf_path.stem,
                "summary": chunk,
                "authors": [{"name": "Internal Canon"}],
                "published": "internal",
                "source": "internal_canon",
                "metadata": {
                    "source": "internal_canon",
                    "path": str(pdf_path),
                    "chunk_index": index,
                },
            }
        )
    return documents


def load_corpus(corpus_dir: Path, *, chunk_size: int = 1800, overlap: int = 250) -> int:
    store = ArxivSmartStore()
    indexed = 0
    for pdf_path in sorted(corpus_dir.glob("*.pdf")):
        text = _extract_text_from_pdf(pdf_path)
        chunks = [chunk for chunk in _chunk_text(text, chunk_size, overlap) if chunk]
        if not chunks:
            continue
        docs = _build_documents(pdf_path, chunks)
        indexed += store.add_papers(docs)
        LOGGER.info("Indexed %d chunks from %s", len(docs), pdf_path.name)
    return indexed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Index internal canon PDFs into the ArXiv vector store")
    parser.add_argument("--corpus-dir", required=True, help="Directory containing PDF files")
    parser.add_argument("--chunk-size", type=int, default=1800)
    parser.add_argument("--overlap", type=int, default=250)
    return parser


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    args = _build_parser().parse_args()
    corpus_dir = Path(args.corpus_dir)
    if not corpus_dir.exists() or not corpus_dir.is_dir():
        LOGGER.error("Invalid corpus directory: %s", corpus_dir)
        return 1
    indexed = load_corpus(corpus_dir, chunk_size=args.chunk_size, overlap=args.overlap)
    LOGGER.info("Indexed %d internal canon chunks.", indexed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
