# Retrieval, evidence, and citations

## Retrieval

- Start with the exact terms in the user's question.
- Expand to synonyms and related legal/commercial terms (for example, terminate / termination / cancellation / expiry; indemnify / hold harmless / defend; renew / extension / successive term).
- Search headings and clause numbers as well as body text.
- Retrieve a passage, then expand to its complete clause and nearby definitions/exceptions.
- Lexical ranking is useful for locating evidence but is not proof that the top-ranked passage answers the question.

## Citation format

Use `[filename, p. N]` for a real source page. For DOCX/TXT without actual pagination, use `[filename, § heading or clause number]`; if the helper has generated chunk/page labels, explicitly mark them as synthetic.

A citation is valid only if:

1. The referenced page or section exists in the extracted source.
2. The cited excerpt occurs verbatim on that page/section (minor whitespace normalization is acceptable).
3. The excerpt supports the nearby claim.

Never fix a bad page reference by silently changing it to another page. Remove it or mark it unverified. Never cite a synthetic page as a real page.

## Not found and conflicts

- Say "I couldn't find this information in the supplied document" when no supporting passage exists.
- If a term is absent but a related clause may address the issue, explain the distinction.
- If two provisions conflict, cite both and describe the conflict. Do not resolve it by guessing which controls.
- If the document is incomplete or OCR is uncertain, qualify any negative finding: "I could not find this in the readable text; pages X–Y were not extractable."

## JSON mode

If the user requests JSON, return valid JSON only, with fields appropriate to the task. For Q&A, a useful schema is:

```json
{
  "answer": "...",
  "found": true,
  "citations": [
    {"document": "contract.pdf", "page": 3, "excerpt": "..."}
  ],
  "limitations": []
}
```

If no evidence is found, use `found: false`, an explicit not-found answer, and an empty citations array. Do not fabricate values to satisfy a schema. Make at most one repair attempt if JSON is malformed.
