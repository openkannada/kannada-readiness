# Karnataka government PDFs

- `audit-pdfs.csv`: the 552 PDF rows of the November 2026 audit of 50 Karnataka government sites (crawled 18 and 19 November 2026), with the columns the scorecard uses. Source file SHA-256: `8731e0def8b9410010d0691f8690704d9c7815a075191d05d779aced37b5f4e7`. Classes: `legacy`, `mixed`, `unicode`, `scanned`, `no-kannada`; `unicode_text_layer_damaged` is `yes` when more than 15% of Kannada words start with a detached vowel sign or are a lone consonant.
- `english-text-layers.jsonl`: written by `kready measure gov-pdfs`. Each `no-kannada` PDF from the same sample, downloaded again, read with `pdftotext`, scored and deleted: Latin letters, the share of broken tokens (single letters other than a and I, runs over 25 letters, unmapped glyphs) and the share of words of 3 or more letters that en_US accepts.

The Kannada side changes only when the audit is rerun on a fresh sample; the English side follows it.
