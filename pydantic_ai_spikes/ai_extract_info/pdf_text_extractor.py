from pathlib import Path
from typing import Any, cast

import pymupdf
from pymupdf import Document, Page



BlockType = tuple[float, float, float, float, str, int, int]

DocumentExtractionResult = dict[tuple[int, int], Any]
DocumentSourceIdentifier = str | Path

class PdfTextExtractor():

    def extract_text_content(
        self, document_source_identifier: DocumentSourceIdentifier  
    ) -> str:

        source: Path = Path(document_source_identifier)

        document_content: str = ""
        document: Document = pymupdf.open(source)

        page_index: int
        page: Page

        for page_index, page in enumerate(document):  # type: ignore

            blocks: list[BlockType] = cast(
                "list[BlockType]",
                page.get_text("blocks"),  # pyright: ignore[reportUnknownMemberType]
            )

            block: BlockType

            for block in blocks:

                _, _, _, _, content, block_no, block_type = block
                if block_type == 0:
                    document_content +=   content.strip()

        return document_content
