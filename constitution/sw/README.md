# Katiba ya Jamhuri ya Muungano wa Tanzania ya mwaka 1977 (Sura ya 2), Kiswahili

Language: Kiswahili (sw). Official text of the Constitution in Kiswahili, Revised Edition (Cap. 2) with all amendments up to the Fourteenth Amendment (Act No. 1 of 2005), printed under section 4 of the Laws Revision Act (G.N. No. 150 of 2005). This is the same consolidation as the English version in the parent folder (`constitution/`), in force from 2005-04-22.

Source: Office of the Solicitor General e-library, <https://elibrary.osg.go.tz/handle/123456789/254> (file <https://elibrary.osg.go.tz/bitstreams/820526af-351f-49c1-86fa-81fa39936189/download>), retrieved 2026-12-11, sha256 `5139799cdb5a39aaba7e222207d0dafde4d3b1367c6b54305c31d55f0eb3a241`.

One file per provision, with the same file names as the English version: `title.md`, `preamble.md`, `art-NNN.md` (162 articles, including 46A, 46B, 53A, 59A, 59B, 107A, 107B, 110A, 113A and 120A), `sch-1.md` and `sch-2.md` (Nyongeza ya Kwanza and ya Pili), and `structure.md` (chapters, parts and sub-headings with the first article under each). The article set equals the English one: 162 of 162, none missing on either side.

Notes on the text:
- Article titles are the titles of the Contents (Yaliyomo). The margin references to amending Acts are left out; the English `notes.json` records them.
- Where the source prints an article as repealed, the bracketed repeal note is the article text (for example Article 10).
- Runs of dashes after a lead-in word are reduced to one hyphen. A word split by a line-end hyphen is joined where the joined word occurs elsewhere in the text, otherwise the hyphen is kept (`ki-wazi`). Spacing and punctuation errors of the print (for example `vinginevyo,neno`) are kept.
- Checked against an independent text extraction of the same PDF: all words of 161 of 162 article files occur in order; Article 109 differs from the extraction in one place (`kufanya kazi` here, `kufanyakazi` in the extraction). No word of the output is absent from the source.

Reproduce: `python -X utf8 tools/constitution/append_sw.py` (needs `pypdf` and `pdftotext`).
