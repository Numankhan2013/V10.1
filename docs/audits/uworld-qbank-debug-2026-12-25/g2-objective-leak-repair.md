# G2 leaked educational objectives — 2026-12-25

Eight verified records stored the next question's vignette, and sometimes that
next question's explanation, inside `educational_objective`. Each objective was
replaced with the Educational objective printed on the source PDF for that same
question id. The next-question text was not kept.

| ID | Collection | Source | Restored objective |
|---|---|---|---|
| `UWORLD_8569` | Dermatology | p339 | First-line treatment options for localized psoriasis… |
| `UWORLD_2011` | Renal | p78 | Renal excretion of a drug is dependent on the three printed bullets. p77 cuts the list off. |
| `UWORLD_11592` | Psychiatry | p266 | Oppositional defiant disorder is a behavioral disorder of childhood… |
| `UWORLD_11605` | Psychiatry | p388 | Stimulant intoxication can present with paranoid ideation… |
| `UWORLD_483` | Microbiology | p159 | Human papilloma virus (HPV) is a small DNA virus… |
| `UWORLD_472` | Microbiology | p261 | Tertiary syphilis can result in thoracic aortic aneurysm… |
| `UWORLD_15027` | Microbiology | p736 | Clostridium septicum is a spore-forming… organism… |
| `UWORLD_1648` | Microbiology | p1413 | Oseltamivir is a neuraminidase inhibitor… |

Reviewed batches, `fixes.json`, `normalized.jsonl`, and manifest `jsonl_sha256`
were updated together. `source_record_sha256` matches the repaired jsonl row.
Keys, percentages, explanations, and figures were not edited.
