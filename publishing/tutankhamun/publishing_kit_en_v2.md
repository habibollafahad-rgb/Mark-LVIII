# YouTube Publishing Kit — English Version
### Version 2.0 · verified 13 December 2026
> Every number below is measured from the actual files (Drive metadata + SRT analysis), not estimated.

## Files
| File | Description (measured) |
|---|---|
| `tutankhamun_documentary_en.mp4` | 1920×1080, **4:36.5**, 50.2 MB |
| `tutankhamun_en.srt` | English subtitles, **31 cues** ✓ (first cue 5.4s, last ends 4:23.3) |
| `thumbnail_en.jpg` | Thumbnail, **1280×720** ✓ |

## Title
```
The Door Opened After 3,200 Years: How Tutankhamun's Tomb Was Discovered
```
That is 73 characters — under the 100-character limit, but around 60 survives on a phone. Shorter options:

```
3,200 Years Later: The Door That Revealed Tutankhamun
```
```
"Can You See Anything?" — The Discovery of Tutankhamun's Tomb
```

## Description (copy-paste)
```
From a single step found in November 1922 — this is the step-by-step story of the discovery of Tutankhamun's tomb, the truth behind the "curse" rumours, and the questions modern science is still trying to answer.

⏱ Chapters:
00:00 Hook — The Valley of the Kings
00:27 The Boy Pharaoh
00:48 Robbery and Obscurity
01:13 Carter's Gamble
01:48 4 November 1922
02:16 By Candlelight
02:51 The Burial Chamber & "the Curse"
03:32 Modern Science
04:06 Epilogue

📚 Sources:
Griffith Institute, University of Oxford — Tutankhamun: Anatomy of an Excavation
Hawass et al., JAMA 2010;303(7):638–647 — Ancestry and Pathology in King Tutankhamun's Family
2005 CT Scan Report, Supreme Council of Antiquities
Nature 111 (1923); The Lancet (2003); Smithsonian Magazine; Encyclopaedia Britannica

🖼 Image credits:
Harry Burton (1879–1940), Griffith Institute archive — public domain
Library of Congress, Matson Photograph Collection — public domain
Gary Todd (CC0), Wikimedia Commons
Modern valley view — AI-generated

🤖 Transparency note:
This video uses an AI-generated narration voice (ElevenLabs) and one AI-generated modern valley shot. The 1920s photographs are historical archive images, public domain via Harry Burton and the Library of Congress. Every fact has been checked against the sources listed above.

#Tutankhamun #KingTut #AncientEgypt #Documentary #History
```

### ⚠️ The chapters in the old kit were wrong
Version 1.0 listed 00:21 / 00:43 / 01:09 / 01:44 / 02:13 / 02:49 / 03:30 / 04:04 — four land 3.8–7.4 seconds inside the wrong sentence, and four land in a silent gap between lines. Those are the **Bengali** chapter positions copied across — the English cue sheet runs on different timings. At 00:21 the narration is still mid-sentence ("No one knew…"), so clicking a chapter landed in the middle of an unrelated line. The list above is built from where each English cue actually begins:

| Timestamp | Length | What is playing | Cue |
|---|---|---|---|
| 00:00 | 27 s | "The Valley of the Kings in Egypt…" | 1 (5.400s) |
| 00:27 | 21 s | "Its owner: Tutankhamun…" | 4 (26.060s) |
| 00:48 | 25 s | "The tomb was not truly safe…" | 7 (47.880s) |
| 01:13 | 35 s | "The year is now 1922. For years, Howard Carter…" | 10 (72.740s) |
| 01:48 | 28 s | "November the fourth…" | 14 (107.360s) |
| 02:16 | 35 s | "The twenty-fifth. The first door is opened…" | 17 (135.540s) |
| 02:51 | 41 s | "For months, the contents are catalogued…" | 21 (170.800s) |
| 03:32 | 34 s | "Today we see Tutankhamun through the eyes of science…" | 25 (211.580s) |
| 04:06 | 31 s | "History sometimes waits for a single step." | 29 (245.680s) |

YouTube's rules met: first timestamp `00:00`, at least three timestamps, ascending order, every chapter ≥ 10 seconds, digits in plain ASCII.

Each mark is `ceil(cue start)` — the first whole second *after* the sentence begins. That matters: `00:26` would fall at 26.000s while cue 4 only starts at 26.060s, so the viewer lands on the tail of the previous line. Check any list against the cue sheet with:

```
python3 check_chapters.py --lang en --srt source/tutankhamun_en.srt
```

## Tags
```
Tutankhamun, King Tut, Howard Carter, Valley of the Kings, ancient Egypt, Egypt documentary, mummy curse, archaeology, KV62, Griffith Institute, 1922 discovery, Harry Burton
```
173 characters — comfortably inside YouTube's 500-character total.

## Upload checklist
- [ ] Studio → **Attributes → "AI use" → Yes** (AI narration; AI-generated modern valley shot)
- [ ] Upload subtitles: `tutankhamun_en.srt`, language **English**
- [ ] Set thumbnail `thumbnail_en.jpg`
- [ ] Paste the description above and confirm the timestamps turn **blue links** on the watch page
- [ ] Keep source links in the description for educational use

## Before you upload: one 30-second check
The English cue sheet opens at the same 5.4 s as the Bengali one, then runs about 4 seconds ahead by cue 3, and about 6 seconds behind again by cue 13. That is fine if the cues were authored against this video — but it does mean the two files were not cut from the same timing pass. Play cues **1, 14 and 25** against the video once. If the voice matches the text, nothing to do.

## Disclosure notes (2026)
- The AI label now sits **below the player** (long-form) and as a **direct overlay on Shorts** — not only in the expanded description.
- Disclosing does not reduce reach or monetisation; YouTube states this explicitly.
- Disclosed by mistake? Attributes → change the survey to **No**; the label is removed in most cases (not if it came from YouTube's own AI tools or C2PA metadata).
- The field name drifts between Studio updates ("Altered content", "AI use"). If the exact label is missing, look in the **Attributes** section.
