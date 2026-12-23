---
# The FOxTROT trial protocol, version 8.0 (card #454): a public trial protocol, read by spec §5.2. Pages are
# physical (physical = printed + 3: the front matter i, i, ii). The outline is the table of contents (p. 3), which
# lists chapters and appendices only. The cover's names (trial management group, committees, contacts) and the PDF's
# document properties are never read. The grading scheme holds the wordings the claims of F2–F4 will print; each part
# adds the wordings its claims need. The delegating wordings are open (the maintainer, 2026-12-15), and so are
# "optional" and "not mandatory", which leave the action to choice (the maintainer, 2026-12-23, #509).
id: sources/foxtrot-8.0
type: source
lang: en
kind: studienprotokoll
title: 'FOxTROT Fluoropyrimidine, Oxaliplatin & Targeted Receptor pre-Operative Therapy for colon cancer'
short_label: FOxTROT protocol 8.0
version: '8.0'
date: '2016-09-18'
provenance:
  version:
    at: sources/foxtrot-8.0#page=1
    quote: Protocol – Version 8.0, 18 September 2016
  date:
    at: sources/foxtrot-8.0#page=1
    quote: Protocol – Version 8.0, 18 September 2016
register_numbers:
- register: ISRCTN
  number: '87163246'
  source:
    at: sources/foxtrot-8.0#page=2
    quote: 'ISRCTN number: 87163246'
- register: EudraCT
  number: 2007-001987-55
  source:
    at: sources/foxtrot-8.0#page=2
    quote: 'EudraCT number: 2007-001987-55'
url: https://www.birmingham.ac.uk/documents/college-mds/trials/bctu/foxtrot/foxtrot-protocol-v8.0-18092016.pdf
content_hash: sha256:79c769e97337e08cfa5157169a7a9e36992fed03db742d2c4f7787b80a9f9b4c
media_type: application/pdf
license: publicly provided, no licence statement in the document
outline:
- section: '1'
  title: BACKGROUND
  page: 4
- section: '2'
  title: TRIAL DESIGN
  page: 9
- section: '3'
  title: PATIENT ENTRY
  page: 11
- section: '4'
  title: TREATMENT
  page: 14
- section: '5'
  title: SAFETY MONITORING PROCEDURES
  page: 19
- section: '6'
  title: SIZE, STATISTICS & DATA MONITORING
  page: 22
- section: '7'
  title: ORGANISATION
  page: 23
- section: A
  title: Panitumumab expected toxicities
  page: 26
- section: B
  title: Pre-operative radiological staging for colon cancer
  page: 27
- section: C
  title: Histological assessment
  page: 28
- section: D
  title: The OxMdG regimen
  page: 34
- section: E
  title: The 3-weekly OxCap (XelOx) regimen
  page: 37
- section: F
  title: Administration of panitumumab
  page: 40
- section: G
  title: References
  page: 43
grading_scheme:
  wordings:
  - verb: must
    source:
      at: sources/foxtrot-8.0#page=14
      quote: The patient's written consent to participate in the trial must be obtained before randomisation
  - verb: should
    negated: should not
    source:
      at: sources/foxtrot-8.0#page=10
      quote: efficacy to OxMdG but should not be used in patients randomised for panitumumab
  - verb: at the decision of
    open: true
    source:
      at: sources/foxtrot-8.0#page=12
      quote: surgery and chemotherapy can be given at the decision of the surgical and oncology teams
    provenance:
      open: modelling
    rationale: The wording leaves the decision to the teams it names, so a directive printing it hands over the weighing rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: at the discretion of
    open: true
    source:
      at: sources/foxtrot-8.0#page=15
      quote: may, however, start later at the discretion of the treating oncologist
    provenance:
      open: modelling
    rationale: The wording leaves the decision to the role it names, so a directive printing it hands over the weighing rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: will
    negated: will not
    source:
    - at: sources/foxtrot-8.0#page=17
      quote: Surgical morbidity will be recorded intra-operatively
    - at: sources/foxtrot-8.0#page=14
      quote: they will not receive panitumumab regardless of RAS status
  - verb: as per usual practice
    open: true
    source:
      at: sources/foxtrot-8.0#page=18
      quote: Follow-up after surgery will include regular clinical follow-up as per usual practice
    provenance:
      open: modelling
    rationale: The wording leaves the decision to the practice of whoever follows the patient up, so a directive printing it
      hands over the weighing rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: as per standard clinical practice
    open: true
    source:
      at: sources/foxtrot-8.0#page=18
      quote: CT scans will be performed as per standard clinical practice
    provenance:
      open: modelling
    rationale: The wording leaves the decision to the practice of whoever orders the scan, so a directive printing it hands
      over the weighing rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: left to clinical discretion
    open: true
    source:
      at: sources/foxtrot-8.0#page=18
      quote: The use of investigations after 3 years is left to clinical discretion
    provenance:
      open: modelling
    rationale: The wording leaves the decision to the clinicians, so a directive printing it hands over the weighing rather
      than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: optional
    open: true
    source:
      at: sources/foxtrot-8.0#page=18
      quote: colonoscopy for metachronous disease is optional as long as full bowel examination was performed prior to surgery
    provenance:
      open: modelling
    rationale: The wording leaves the action to choice, so a directive printing it neither prescribes the action nor advises
      against it (spec §5.2, a choice is not a prohibition).
  - verb: mandatory
    negated: not mandatory
    negated_open: true
    source:
      at: sources/foxtrot-8.0#page=18
      quote: 2 year colonoscopy is not mandatory if full bowel examination has been performed prior to surgery
    provenance:
      negated_open: modelling
    rationale: Only the negated form weighs. "Not mandatory" lifts the obligation and leaves the action to choice, so a directive
      printing it does not advise against the action; "mandatory" prescribes it (spec §5.2, a choice is not a prohibition).
  - verb: recommended
    negated: not recommended
    source:
      at: sources/foxtrot-8.0#page=15
      quote: It is not recommended to cross over regimens
  - verb: can opt to
    open: true
    source:
      at: sources/foxtrot-8.0#page=10
      quote: Clinicians can opt to use a shorter 12-week course of chemotherapy
    provenance:
      open: modelling
    rationale: The wording hands the choice to the clinicians it names, so a directive printing it leaves the weighing to them rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: with a choice
    open: true
    source:
      at: sources/foxtrot-8.0#page=14
      quote: with a choice (not randomisation) between two alternative regimens
    provenance:
      open: modelling
    rationale: The wording leaves the choice between the options open, so a directive printing it hands over the weighing rather than prescribing the action (spec §5.2, a delegation is not a gap).
  - verb: may
    source:
      at: sources/foxtrot-8.0#page=14
      quote: patients may be randomised either by the surgeon or by the oncologist or the nurse
  - verb: can
    source:
      at: sources/foxtrot-8.0#page=13
      quote: RAS testing can be initiated immediately the patient is introduced to the trial concept
  - verb: required
    negated: not required
    source:
      at: sources/foxtrot-8.0#page=13
      quote: oral contrast not required in obstructed patients
  - verb: need to
    negated: do not need to
    source:
      at: sources/foxtrot-8.0#page=20
      quote: do not need to inform MHRA or main REC
  - verb: it is better to
    source:
      at: sources/foxtrot-8.0#page=15
      quote: it is better to administer the first cycle as an in-patient
  - verb: it is possible to
    source:
      at: sources/foxtrot-8.0#page=16
      quote: it is possible to send 20 unstained tumour sections
---

# FOxTROT Fluoropyrimidine, Oxaliplatin & Targeted Receptor pre-Operative Therapy for colon cancer

source `sources/foxtrot-8.0`
