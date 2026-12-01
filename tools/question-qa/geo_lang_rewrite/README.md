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

## Round 4: محاسبة، الحضارات القديمة، اقتصاد ومال، علم السلوك البشري، IQ
- محاسبة: rebalanced 62/56/62 → 60/60/60 (kept existing, added 4 medium).
- الحضارات القديمة: grown from 90 → 180 (60/60/60) with new validated questions.
- IQ: rebuilt with computed-answer number/letter sequences plus hand-verified logic, analogies and riddles (previously only repetitive sequences).
- اقتصاد ومال, علم السلوك البشري: audited, already 60/60/60 and validator-clean; unchanged.
Backup: `../backups/culture2_before_rewrite.json`. Files prefixed `round4_`.

## Round 5: رياضيات، الغاز محيرة، فوازير، براندات، Logos
- رياضيات: regenerated with computed answers and mistake-based distractors (easy arithmetic → multi-step/percent/fractions → algebra, geometry, combinatorics, GCD/LCM, interest).
- الغاز محيرة: rebuilt from many puzzle templates (capped per template) plus hand-checked riddles; fixes the earlier gender/wording glitches.
- براندات: rebalanced 65/62/53 → 60/60/60 with extra hard questions. (Hidden category in the app.)
- فوازير: audited, already 60/60/60 and clean; unchanged.
- Logos: no rows exist in the question tables (and the category is hidden), so nothing to fix.
Backup: `../backups/puzzles_before_rewrite.json`. Files prefixed `round5_`.

## Round 6: English Lang, English Questions, تكنولوجيا, هواتف ذكية, سيارات
- English Lang: rebuilt as vocabulary (EN→AR and AR→EN) with same-part-of-speech distractors, tiered by word difficulty.
- English Questions: rebuilt grammar/vocabulary/idioms/figures-of-speech set (removed wrong items such as "Hard bread = alliteration").
- تكنولوجيا, هواتف ذكية, سيارات: fact tables (country, founder, founding year, model→brand, chip/UI→maker, logos) plus hand-checked concept questions; uncertain facts dropped.
- `أسئلة إنجليزية` has no rows in the question tables.
Backup: `../backups/eng_tech_before_rewrite.json`. Files prefixed `round6_`.

## Round 7: بنات فقط, سبيستون, إسلامي, سيرة نبوية, فتوحات إسلامية
- بنات فقط: rebuilt (makeup/skincare terms, fabrics, jewelry/gems, fashion houses by country/founder/year); removed nonsensical items.
- سبيستون: rebuilt around anime/manga facts (creators, leads, techniques, years, Ghibli, classic Arab-dubbed series); previously had 15 rule-violating rows and unverifiable dub trivia.
- إسلامي: audited, already 60/60/60 and clean; unchanged.
- سيرة نبوية, فتوحات إسلامية: kept existing questions, rebalanced to 60/60/60 with added dated/factual questions; removed one ambiguous item.
- Not touched: سيفورا (hidden brand category), رمضان (160 rows; left for a later round).
Backup: `../backups/girls_kids_islam_before_rewrite.json`. Files prefixed `round7_`.

## Round 8: سيفورا, حيوانات, حيوانات خطيرة, كائنات البحر, رمضان, أكل عربي, أكلات العالم, الإمارات, دبي, الأردن, السعودية, الكويت
- سيفورا: rebuilt around the Sephora brand, perfumes (houses, notes, families, owners) and makeup brands (country/founder/year/product→brand).
- حيوانات, حيوانات خطيرة: rebuilt from fact tables (class, diet, habitat, baby names, sounds, venom/weapon, records) plus hand-checked items; ambiguous "where does X live" items removed.
- كائنات البحر, رمضان, أكل عربي, أكلات العالم: rebalanced to 60/60/60; junk and near-duplicate items removed (cap per repeated answer), new verified questions added.
- الإمارات, دبي, الأردن, السعودية, الكويت: new verified fact questions placed first; remaining slots filled with the old questions that pass the validator (max 6 per repeated answer). The old filler questions were **not** individually fact-checked.
- Not touched: عُمان, فلسطين, سوريا, لبنان (Arab countries), حشرات (kids table, different schema, 360 rows), and the sports/films/series/music/TV groups.
Backups: `../backups/animals_food_ramadan_before_rewrite.json`, `../backups/arab_countries_before_rewrite.json`, `../backups/sephora_before_rewrite.json`. Files prefixed `round8_`.

## Round 11: Logos and براندات become image questions
- **Logos** (`logoo` table, 175 rows before): audited every image. Dropped 34 unusable ones (obscure/generic art, wordmark-only logos such as Dell/Intel/Vaio/LG, a broken image, a tobacco brand, duplicates). Cleaned baked-in checkerboard backgrounds and black corners, cropped to the logo, and **blacked out any visible brand name** (Puma, Burger King, LEGO, IKEA, Visa, Ford, KFC, Harley-Davidson, Aston Martin, VLC/Safeway watermarks). Wrong multiple-choice options (e.g. "Swinging Wings", "Saul Foods") replaced with real brands from the same industry. 141 questions, 47/47/47. New images are in bucket `logoo/v2/`; the old images are untouched.
- **براندات** moved from text questions in `Sin-Jim1` to image questions in `logoo` (the app uses the first table that owns a category, so the text rows had to go). 155 brands, 52/52/51, images from [Simple Icons](https://github.com/simple-icons/simple-icons) (CC0), picked only when the glyph contains no brand name, rendered in the brand colour. Bucket `brands/`.
- Brand logos are still trademarks of their owners even though the icon files are CC0.
- Counts are below 180 because there are not enough free, name-free images.
- Backups (force-added): `logoo_before_rewrite.json`, `brands_text_before_images.json`.

## Round 10: music (أغاني, أم كلثوم, عبد الحليم, عمرو دياب, تامر حسني, لمن الاغنية, من غنى ؟)
- Rebuilt to 60/60/60 from: song→singer / lyric-opening→singer tables, artist fact questions (nicknames, birthplace, films, composers, lyricists, spouses), plus the old questions that pass the validator (duplicates removed).
- The old per-artist trivia that was kept (album years, arrangers, etc.) was not individually fact-checked.
- Not changed: `حمو بيكا` (only ~38 valid unique questions exist, not enough to rebuild reliably), and the media-based categories in the `Fanan` table (`خمن الأغنية` audio clips, `فنانون عرب` artist photos), whose answers can't be verified from text.
- Backups: `tools/question-qa/backups/` is gitignored, so earlier rounds' backups only existed in the working container. This PR force-adds all of them (`git add -f`) so the old rows can be restored.

## Round 9: حشرات (`kids` table)
- The old category had 360 rows = 180 questions each stored twice (every question duplicated), 124 rows rule-violating, and many odd/incorrect items.
- Rewritten to 180 unique questions (60/60/60): kept the solid old questions, added verified insect facts (anatomy, life cycle, orders, bees/ants, disease vectors, Quran mentions, records, scientific names).
- This table's question column is `questions` (not `question`) and `used` is a boolean; `apply(..., qcol='questions', extra=lambda q,o:{'used':False,'image_url':None})`.
Backup: `../backups/insects_before_rewrite.json`. Files prefixed `round9_`.

## Round 12: فلسطين
- Rebuilt to 60/60/60: kept the old questions that pass the validator, removed wrong or ambiguous ones (e.g. "highest peak = Mount Gerizim", "Dome of the Rock stands on the Mount of Olives"), cut the repetitive "city X is in which country?" items to three, and added new verified questions (dates, institutions, places, culture, sport). The kept old questions were not all individually fact-checked.
- Backup of the old rows: `tools/question-qa/backups/arab_countries_before_rewrite.json` (already in the repo).

## Round 13: IQ 600 tier made harder
- A 600-point IQ question was reported as easy (e.g. n²+1 sequences, handshakes, sum 1..100). Kept 6 genuinely hard 600s (last digits of big powers, cats puzzle, clock hands, average speed, divisors of 36) and replaced the other 54 with computed-answer questions: second-order recurrences, cubic and alternating sequences, modular powers, trailing zeros, inclusion–exclusion counting, permutations with repeats, probability, work-rate and clock-angle puzzles. 60/60/60 kept, all validator-clean.
- Script: `round13_iq_hard.py` (dry run by default; `--apply` writes). Backup: `../backups/iq_before_hard.json`.
