# Data licenses

The code of this repository is GPL-3.0-or-later. The data is not ours: it comes from the sources below, each under its own terms. This file records the source address, commit and license of every external input, as [`NOTICE`](NOTICE) does in short form. The machine-readable record per file is [`REUSE.toml`](REUSE.toml), and the license texts are in [`LICENSES/`](LICENSES).

## Inputs

### PsychonautWiki Journal v11.11: `sources/base/Substances.json`

| | |
| --- | --- |
| File here | [`sources/base/Substances.json`](sources/base/Substances.json), vendored untouched |
| Repository | <https://github.com/isaakhanimann/psychonautwiki-journal-android> (archived) |
| Tag | `v11.11` |
| Commit | `73f013752cea2f05558c1ed091cdccd3dfcde62b` |
| Path in the repository | `app/src/main/assets/Substances.json` |
| Source address | <https://raw.githubusercontent.com/isaakhanimann/psychonautwiki-journal-android/73f013752cea2f05558c1ed091cdccd3dfcde62b/app/src/main/assets/Substances.json> |
| SHA-256 | `a2300bea9bf8013fc97c4279eeb7393f1800766ec55455ac117502a1208a666f` |
| Copyright | Isaak Hanimann |
| License of the repository | [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) |
| License of the content | PsychonautWiki content, see below |

The file is the curated starting point of the dataset. It is never edited: `tests/test_base_file.py` pins its SHA-256, and `.gitattributes` turns off line ending conversion under `sources/`.

In `REUSE.toml` the file is annotated `GPL-3.0-or-later AND CC-BY-SA-4.0 AND CC-BY-4.0`. The first part is what the repository states: its [`README.md` at that commit](https://github.com/isaakhanimann/psychonautwiki-journal-android/blob/73f013752cea2f05558c1ed091cdccd3dfcde62b/README.md), section "License", opens with "Copyright (C) 2022 Isaak Hanimann." and says the app is free software under the GNU General Public License, "either version 3 of the License, or (at your option) any later version". The other two parts are the licenses of the PsychonautWiki content the file holds.

### PsychonautWiki

The substance information in the base file was written by the contributors of [PsychonautWiki](https://psychonautwiki.org). Its terms are on the wiki page [Copyrights](https://psychonautwiki.org/wiki/Copyrights) (read on 2026-11-16, revision 145652).

| Content | License |
| --- | --- |
| Text (summaries, effects, risks, safer use advice) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Semantic data (doses, durations, tolerance, interactions, classes) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Both licenses require attribution, which the dataset carries in its `attribution` list and the release manifest repeats. CC BY-SA 4.0 also requires that adapted text is shared under the same license.

### PsychonautWiki API and wiki: `sources/api/`

`zadrya-data fetch` reads two services, and nothing else in this repository uses the network:

| Service | Address | What is read |
| --- | --- | --- |
| GraphQL API | <https://api.psychonautwiki.org/> | Every substance with its doses, durations, tolerance, classes and interactions, in one query |
| Wiki API (MediaWiki) | <https://psychonautwiki.org/w/api.php> | For each substance name: whether the page exists, its title after redirects, and the id and timestamp of its last revision. No page text |

Their content is PsychonautWiki content under the licenses in the table above: text (for example the `summary` of the API) under CC BY-SA 4.0, semantic data under CC BY 4.0.

The snapshot fetched on 2026-11-17 is committed in [`sources/api/`](sources/api), stored byte for byte, and is the input of the dataset build:

| File | SHA-256 |
| --- | --- |
| [`graphql.json`](sources/api/graphql.json) | `d3a4823953c813f48f85c45ad4e6e16817d674798f9fb8c066aaf520f80dc64e` |
| [`mediawiki.json`](sources/api/mediawiki.json) | `f8ff8b76b191daec12544517a1f038784653ced5d2d0e13ad9cdb09e728ae915` |
| [`snapshot.json`](sources/api/snapshot.json) | `4512dda3df3e85334692e2b1079d65ef7de3d0b35b558195b6912017fdfcee23` |

The snapshot records its own provenance: `snapshot.json` holds the endpoints, the exact query, the client name, the fetch date and the SHA-256 of the other two files, and `mediawiki.json` the id and timestamp of the last revision of every page (382 titles, 9 pages missing, 1 redirect). `load_snapshot` checks that the three files belong together, and `tests/test_api_snapshot.py` pins the three hashes, so the snapshot can never drift silently. `.gitattributes` turns off line ending conversion under `sources/`. The snapshot is annotated `CC-BY-SA-4.0 AND CC-BY-4.0` in `REUSE.toml`.

[`tests/fixtures/api/`](tests/fixtures/api) holds a few recorded answers, trimmed to seven substances and eight page lookups, as test fixtures, with the same annotation.

## Derived data

The dataset this repository builds, `dataset/substances.json`, is derived from the inputs above. The owner decided its license on 2026-11-20 ([ADR 9](docs/adr/0009-dataset-license.md)):

| | |
| --- | --- |
| File here | `dataset/**` |
| License | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), for the dataset as a whole, and in addition [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) for the selection and arrangement taken from the base file |
| SPDX expression | `CC-BY-SA-4.0 AND GPL-3.0-or-later` |
| Copyright | PsychonautWiki contributors, Isaak Hanimann, Zadrya contributors |
| Attribution | the `attribution` list inside the file, repeated by the release manifest |

CC BY-SA 4.0 covers the share-alike text, and CC BY 4.0 lets the semantic data be shared as part of an adaptation under it, with attribution. The `license` of each attribution entry is the license of that source, not of the dataset:

| `name` | `license` |
| --- | --- |
| PsychonautWiki contributors (text) | `CC-BY-SA-4.0` |
| PsychonautWiki contributors (semantic data) | `CC-BY-4.0` |
| PsychonautWiki Journal v11.11, Isaak Hanimann | `GPL-3.0-or-later` |

The GPL part was decided on 2026-11-28, delegated by the owner, as the conservative reading of open question 3 below: the curation of the base file may carry GPL-3.0 terms. A reuser of the dataset as a whole meets both licenses; because CC BY-SA 4.0 is one-way compatible with GPLv3 and CC BY 4.0 allows any terms with attribution, sharing an adaptation under GPL-3.0-or-later with the attribution satisfies both. That compatibility applies to adaptations; a verbatim copy meets both licenses by keeping the attribution, both license texts and the file itself, which is its own source form. This restricts reuse more than CC BY-SA 4.0 alone, and can be relaxed if Isaak Hanimann confirms that the base file is not under the GPL ([ADR 9](docs/adr/0009-dataset-license.md)). The dataset bytes do not state their own license, so this decision did not change them.

`REUSE.toml` annotates `dataset/**` as `CC-BY-SA-4.0 AND GPL-3.0-or-later`, so that no file ever falls back to the default annotation for code. Open question 1 below stays a known risk of this decision.

## Open questions

These are recorded as facts to resolve, not as decisions.

1. **Known open risk: text that may descend from "Disregard Everything I Say".** The [Copyrights](https://psychonautwiki.org/wiki/Copyrights) page says: "Original articles from "Disregard Everything I Say" are probably licensed for any purpose other than commercial use: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)". It also says: "Personal experience report stories and personal user information, not including semantic data, are subject to their owner's copyright" and "File contributions, including, but not limited to images, are subject to their owner's copyright; additional terms may apply". Whether any summary or safer use text in the base file descends from those original articles is not established. The base file has no key that holds experience reports or files. The owner's decision of 2026-11-20 keeps this as a known open risk, not resolved ([ADR 9](docs/adr/0009-dataset-license.md)). What triggers action: a takedown request about any text of the dataset, or a confirmed NC origin of any text. The action is to remove the affected text in a new dataset version, through a reviewed pull request, and to record the case here.
2. **License of the derived dataset.** Resolved on 2026-11-20: CC BY-SA 4.0 for the dataset as a whole, with attribution (see "Derived data" and [ADR 9](docs/adr/0009-dataset-license.md)).
3. **GPL terms of the base file's curation.** Resolved on 2026-11-28, delegated by the owner: the conservative reading, the dataset is also licensed GPL-3.0-or-later for the curation of the base file (see "Derived data" and [ADR 9](docs/adr/0009-dataset-license.md)).
