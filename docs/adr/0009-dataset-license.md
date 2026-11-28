# 9. License of the built dataset

- Status: accepted (license decided by the owner on 2026-11-20; attribution wording decided on 2026-11-28, delegated by the owner)
- Date: 2026-11-21

## Context

The code of this repository is GPL-3.0-or-later. The dataset it builds, `dataset/substances.json`, is derived from two inputs (`DATA_LICENSES.md`):

- the base file `sources/base/Substances.json`, vendored from PsychonautWiki Journal v11.11 by Isaak Hanimann, whose repository is GPL-3.0-or-later;
- the PsychonautWiki API and wiki, through the snapshot in `sources/api/`.

Both hold PsychonautWiki content: text (summaries, effects, risks, safer use advice, tolerance wording) under CC BY-SA 4.0 and semantic data (doses, durations, tolerance times, interactions, classes) under CC BY 4.0, as the wiki page [Copyrights](https://psychonautwiki.org/wiki/Copyrights) states (read on 2026-11-16, revision 145652).

`DATA_LICENSES.md` kept two open questions: whether some text descends from "Disregard Everything I Say", whose original articles the same page calls "probably licensed" CC BY-NC-SA 4.0 (question 1), and the license of the derived dataset (question 2). ADR 2 and ADR 7 held back the first snapshot and the first dataset until question 2 was decided.

## Decision

### The license

The owner decided on 2026-11-20:

> The built dataset is licensed CC BY-SA 4.0 as a whole, with attribution. The possibility that some text descends from "Disregard Everything I Say" (CC BY-NC-SA) stays recorded as a known open risk, not resolved.

`dataset/**` is annotated `CC-BY-SA-4.0` in `REUSE.toml`, with the PsychonautWiki contributors, Isaak Hanimann and the Zadrya contributors as copyright holders. The raw snapshot in `sources/api/` keeps the licenses of what it holds, `CC-BY-SA-4.0 AND CC-BY-4.0`, like the recorded test answers in `tests/fixtures/api/`. The license texts are in `LICENSES/`.

### Why CC BY-SA 4.0 for the whole

- **It covers the share-alike text.** The dataset carries adapted PsychonautWiki text (stripped, merged with the API, checked against the schema). CC BY-SA 4.0 requires an adaptation of that text to be shared under the same license or a compatible one, so the text part can be offered under nothing less restrictive.
- **The CC BY 4.0 data may be included under it.** CC BY 4.0 lets an adapter apply their own license to the adapted material as a whole, provided attribution is kept (its section 3). The semantic data can therefore be offered under CC BY-SA 4.0 together with the text.
- **One file, one license.** Text and data sit in one signed file. Splitting the license by field would leave every reuser to work out which key is under which terms. CC BY-SA 4.0 for the whole is the single license under which every part may be shared.
- The semantic data stays available under CC BY 4.0 from PsychonautWiki itself; this decision only sets the terms under which this repository shares its own compilation.

### Attribution

The wording is the one in ADR 7, which the build writes into the signed bytes (`ATTRIBUTION` in `src/zadrya_data/build.py`) and the release manifest repeats:

| `name` | `license` | `url` |
| --- | --- | --- |
| PsychonautWiki contributors (text) | `CC-BY-SA-4.0` | <https://psychonautwiki.org/wiki/Copyrights> |
| PsychonautWiki contributors (semantic data) | `CC-BY-4.0` | <https://psychonautwiki.org/wiki/Copyrights> |
| PsychonautWiki Journal v11.11, Isaak Hanimann | `GPL-3.0-or-later` | <https://github.com/isaakhanimann/psychonautwiki-journal-android> |

The `license` of each entry is the license of that source, not of the dataset.

**Decided on 2026-11-28 (delegated by the owner): the wording above is accepted as it is.** The reasoning:

- It names every source the dataset is derived from, and each with the license under which that source is offered, which is what CC BY-SA 4.0 and CC BY 4.0 (section 3(a)(1)) and the GPL notice of the base file ask a reuser to keep.
- The two PsychonautWiki entries point to the wiki's Copyrights page, which identifies the contributors and the terms better than any list of names this repository could keep current.
- Keeping it unchanged keeps `dataset/substances.json` 1.0.0 as reviewed: the attribution is inside the signed bytes, so any change to it is a new dataset version.

A later change of the wording is a new dataset version, through a reviewed pull request.

### The known open risk: text under CC BY-NC-SA

The Copyrights page says that "Original articles from "Disregard Everything I Say" are probably licensed for any purpose other than commercial use" under CC BY-NC-SA 4.0. Whether any text field of the dataset (`summary`, `effectsSummary`, `dosageRemark`, `generalRisks`, `longtermRisks`, `saferUse`, `addictionPotential`, `toxicities`, tolerance wording) descends from those articles is not established. If some does, that text cannot be shared under CC BY-SA 4.0, because the non-commercial condition cannot be dropped.

This is recorded, not resolved. What triggers action:

- **a takedown request** from a rights holder about any text of the dataset, or
- **a confirmed NC origin** of any text (a source shows that a field descends from a "Disregard Everything I Say" article or another NC source).

The action is the same in both cases: remove the affected text from the dataset in a new dataset version, through a reviewed pull request, and record the case in `DATA_LICENSES.md`. A published release is never edited (ADR 6), so removal is always a new version. Semantic data is not affected by this risk: the page puts it under CC BY 4.0 regardless of where the article text came from.

### Raised while recording this decision, for the owner

The base file comes from a repository under GPL-3.0-or-later, and its annotation in `REUSE.toml` is `GPL-3.0-or-later AND CC-BY-SA-4.0 AND CC-BY-4.0`. If the selection and arrangement that Isaak Hanimann added to the PsychonautWiki content is itself protected and licensed only under the GPL, a compilation derived from it would carry GPL terms that CC BY-SA 4.0 does not satisfy (CC BY-SA 4.0 is one-way compatible with GPLv3, from BY-SA to GPL, not the reverse). The owner's decision does not address this case. It is recorded as open question 3 in `DATA_LICENSES.md` so that it is not lost; recording it decides nothing, and it stays open until the owner closes it.

## Consequences

- The first snapshot (`sources/api/`) and the first dataset (`dataset/substances.json`) can be committed. They land in one pull request that stays open for the owner's review.
- The dataset file does not state its own license: the schema (ADR 1) has `attribution` and no license field. The license is recorded in `REUSE.toml`, `NOTICE` and `DATA_LICENSES.md`. Release notes and the app's about screen should name it; adding a field to the file would be a schema change.
- Reusers of the dataset must keep the attribution and share adaptations under CC BY-SA 4.0.
- Any text found to come from an NC source is removed in a new version, never relicensed.
