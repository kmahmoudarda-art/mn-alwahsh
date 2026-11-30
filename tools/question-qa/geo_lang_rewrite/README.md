# Geography + Language category rewrite (2026-11-30)

Rewrote جغرافيا وسفر (أعلام العالم، دول، عواصم ودول، عملات العالم، جغرافيا، سياحة و سفر، عجائب الدنيا، الألغاز الجغرافية) and لغة وأدب (لغة عربية، شعر عربي، أمثال شعبية) in Supabase.
Result: 60 easy (200) / 60 medium (400) / 60 hard (600) per category (عجائب الدنيا 30/30/30), every question passes `validate.py`.
Distractors are same-type and same-region (capitals/currencies/flags from the same area, poets from the same era, etc.).
`../backups/geo_lang_before_rewrite.json` holds every row as it was before the rewrite (restore by DELETE category + POST rows).
Scripts here are the generators/question banks used; they need the `apikey` header injected by the environment.

## Round 2 (science + general)
Rewrote علوم, الفضاء والكواكب, جسم الإنسان, اختراعات ومخترعون, معلومات عامة the same way (60/60/60). Backup: ../backups/science_info_before_rewrite.json.

## Round 3 (culture): أرقام قياسية، حقائق مجنونة، عادات غريبة، تاريخ، فلسفة
Same rules as rounds 1–2 (60/60/60 per category at 200/400/600, validator-clean, same-type distractors, no answer in question).
Files are prefixed `round3_`. Backup of the previous live rows: `../backups/culture_before_rewrite.json`.
Tables: `Sin-Jim1` (أرقام قياسية، حقائق مجنونة، تاريخ), `Fam` (عادات غريبة), `falsafa` (فلسفة).
