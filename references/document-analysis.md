# Document analysis workflow

## Reading order

1. Read document metadata and table of contents, if present.
2. Read headings and section structure.
3. Read the complete relevant sections, including tables, footnotes, schedules, definitions, exceptions, and appendices.
4. For long documents, work section by section and maintain a source map. Do not summarize from a small sample while implying the entire document was reviewed.

## Extraction quality

Classify each input:

- `ok`: meaningful text extracted throughout.
- `partial`: some pages/sections could not be read or are likely incomplete.
- `no_text`: no meaningful text extracted.
- `unreadable`: extraction failed or file is corrupt/password-protected.
- `unsupported`: file type is not supported by the available reader.

A searchable PDF may still contain pages with missing text. Check page counts and page-level text. For image-only pages, ask for OCR or a searchable copy. For DOCX, preserve tables as well as paragraphs. If page breaks are not explicitly present, do not pretend paragraph groups are physical pages.

## Summary rules

- Preserve the document's own terminology and scope.
- Distinguish obligations, permissions, prohibitions, conditions, dates, amounts, and exceptions.
- Do not infer a party's intent or the legal effect of a clause beyond what the wording supports.
- Identify defined terms and use them consistently.
- For tables, preserve row/column relationships; do not flatten values in a way that changes their meaning.

## Output structure

Use an executive summary, key points, potential issues, citations, and extraction limitations. For short user questions, answer directly rather than forcing a long report.
