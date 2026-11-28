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

`dataset/**` was annotated `CC-BY-SA-4.0` in `REUSE.toml` (since 2026-11-28 `CC-BY-SA-4.0 AND GPL-3.0-or-later`, see "The GPL terms of the base file's curation" below), with the PsychonautWiki contributors, Isaak Hanimann and the Zadrya contributors as copyright holders. The raw snapshot in `sources/api/` keeps the licenses of what it holds, `CC-BY-SA-4.0 AND CC-BY-4.0`, like the recorded test answers in `tests/fixtures/api/`. The license texts are in `LICENSES/`.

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

### The GPL terms of the base file's curation

Raised while recording the decision above: the base file comes from a repository under GPL-3.0-or-later, and its annotation in `REUSE.toml` is `GPL-3.0-or-later AND CC-BY-SA-4.0 AND CC-BY-4.0`. If the selection and arrangement that Isaak Hanimann added to the PsychonautWiki content is itself protected and licensed only under the GPL, a compilation derived from it would carry GPL terms that CC BY-SA 4.0 does not satisfy (CC BY-SA 4.0 is one-way compatible with GPLv3, from BY-SA to GPL, not the reverse). The decision of 2026-11-20 did not address this case, and it was recorded as open question 3 in `DATA_LICENSES.md`.

**Decided on 2026-11-28 (delegated by the owner): the conservative reading.** The selection and arrangement of the base file may carry GPL-3.0 terms, so the dataset is distributed under CC BY-SA 4.0 and, in addition, under GPL-3.0-or-later for whatever the base file's curation contributes. `dataset/**` is annotated `CC-BY-SA-4.0 AND GPL-3.0-or-later` in `REUSE.toml`: a reuser of the dataset as a whole must meet both licenses, CC BY-SA 4.0 for the PsychonautWiki content and GPL-3.0-or-later for the curation that comes from the base file.

The reasoning:

- **Nothing is known that rules the GPL out.** The repository of the base file states GPL-3.0-or-later and says nothing separate about `Substances.json`. When the terms of an input are uncertain, the reading that asks more of reusers is the one that cannot be wrong against its author.
- **The two licenses can be met together.** CC BY-SA 4.0 is one-way compatible with GPLv3: Creative Commons lists GPLv3 as a compatible license for BY-SA 4.0 adaptations, so the share-alike text can be shared under GPLv3 terms. CC BY 4.0 lets the semantic data be shared under the adapter's own terms with attribution, GPLv3 included. A reuser can therefore satisfy both by sharing an adaptation of the whole under GPL-3.0-or-later, keeping the attribution. That compatibility applies to adaptations; a verbatim copy meets both licenses by keeping the attribution, both license texts and the file itself, which is its own source form.
- **It costs Zadrya nothing.** Zadrya's own use already meets GPL terms, since the app is GPL-3.0-or-later.
- **The bytes do not change.** The dataset does not state its own license (see "Consequences"), and its `attribution` already names the base file with `GPL-3.0-or-later`. `dataset/substances.json` stays 1.0.0, byte for byte; only `REUSE.toml`, `NOTICE` and `DATA_LICENSES.md` change.

**This choice restricts reuse more than CC BY-SA 4.0 alone.** Someone who wants the dataset under CC BY-SA 4.0 only, for example to combine it with material whose license is compatible with CC BY-SA but not with the GPL, cannot rely on this repository's terms for the curation of the base file. The semantic data stays available under CC BY 4.0, and the text under CC BY-SA 4.0, from PsychonautWiki itself.

**It can be relaxed later.** If Isaak Hanimann confirms that the base file, or its selection and arrangement, is not under the GPL (or licenses it under terms compatible with CC BY-SA 4.0), the GPL part can be dropped: change the annotation of `dataset/**` back to `CC-BY-SA-4.0` and update `NOTICE` and `DATA_LICENSES.md` in a reviewed pull request, with the confirmation recorded there. Dropping the GPL part does not touch the dataset bytes, so it needs no new dataset version unless the attribution changes.

## Consequences

- The first snapshot (`sources/api/`) and the first dataset (`dataset/substances.json`) can be committed. They land in one pull request that stays open for the owner's review.
- The dataset file does not state its own license: the schema (ADR 1) has `attribution` and no license field. The license is recorded in `REUSE.toml`, `NOTICE` and `DATA_LICENSES.md`. Release notes and the app's about screen should name it; adding a field to the file would be a schema change.
- Reusers of the dataset must keep the attribution and meet both CC BY-SA 4.0 and GPL-3.0-or-later (`CC-BY-SA-4.0 AND GPL-3.0-or-later`); sharing an adaptation under GPL-3.0-or-later with the attribution satisfies both.
- Any text found to come from an NC source is removed in a new version, never relicensed.
