# Chapter 13 helper rollout, 2026-12-29

Chapter 13 (34 verses, 420 word rows) under the four laws (see the
chapter-1 ledger Addenda 1–6, chapter-3/5/6/7/8/9/10/11/12 rollouts).
22 cells changed:

- **`uvāca` voice**: HI बोले → कहा at 13.01.
- **Alternate senses out of brackets** (base = literal's word): 13.02
  `matam` मानिएको, अभिमत / माना गया, अभिमत; 13.06 `dhṛtiḥ` धृति, धैर्य
  (both literals read धृति); 13.09 `anabhiṣvaṅgaḥ` HI ममता न रखना, न
  चिपकना; 13.11 `anyathā` भिन्न, अर्कै / भिन्न, अन्यथा; 13.16 `grasiṣṇu`
  संहारकर्ता, निल्ने / संहारकर्ता, निगलने वाला; 13.18 `upapadyate` NE योग्य
  हुन्छ, प्राप्त गर्छ; 13.27 `tiṣṭhantam` स्थित, रहेको / स्थित, विद्यमान.
- **Literal's own word promoted to base**: 13.07 HI stem-first glosses →
  meaning-first to match both literals and the NE pattern
  (`amānitvam` विनम्रता, अमानित्व; `adambhitvam` दम्भ का अभाव, अदम्भित्व —
  pin in `test_title_audit_regressions.py` synced, no sourced rationale;
  `ārjavam` सरलता, आर्जव; `śaucam` पवित्रता, शौच); 13.09 `anabhiṣvaṅgaḥ`
  NE → नटाँसिनु, ममता नराख्नु; 13.18 `madbhāvāya` HI → मेरी अवस्था के लिए,
  मेरे भाव के लिए; 13.18 `upapadyate` HI → प्राप्त होता है, समर्थ होता है;
  13.24 `sāṅkhyena` साङ्ख्य (ज्ञान) → ज्ञान, साङ्ख्य / ज्ञान, सांख्य.

Checked and kept: meaning-base + stem-bracket (8.23 class) at 13.06
`saṅghātaḥ`, 13.26 `sthāvarajaṅgamam`, 13.28 `gatim`; compound-split
helpers 13.21 `sat` (र), `yoni` (का); interrogative *yat*/*yaḥ* at 13.03
bare (kim-family, 8.01 precedent — copula brackets reserved for
declarative relative identifications); 13.02 `yat` bare (identification
reading, copula belongs to *matam*); finite relatives (13.01/13.23/13.27/
13.29/13.34) bare; true genitives (13.02/13.34 *kṣetrakṣetrajñayoḥ* marked
once on the dvandva's second member, 13.08 list-end marking, 13.15, 13.17,
13.20) fused own-case.

387 tests OK; full `python3 build.py` green. Onto the open PR branch;
not merged (batch merge at the end).
