---
# Card #449, question 4: a draft visit axis (spec §5.2 'The tree': visits and phases a dimension axis), proposed,
# tested by tools/axes.py, never asserted. Its values are the column heads of both schedules, merged where they read
# alike. Statements whose place prints an event (a delay, a pregnancy, a contraindication) or a time no column names
# (after 3 years) are unplaced.
id: axes/foxtrot-visit
type: axis
lang: en
label: Visit
short_label: Visit
carrier: dimension
slot: visit
values:
- concepts/visit-prior-to-patient-entry
- concepts/visit-prior-to-1st-treatment-cycle
- concepts/visit-after-each-6-week-treatment-cycle
- concepts/visit-prior-to-subsequent-treatment-cycles
- concepts/visit-before-surgery
- concepts/visit-after-surgery
- concepts/visit-before-1st-post-op-chemotherapy
- concepts/visit-clinical-follow-up-visit
- concepts/visit-1-year-post-randomisation
- concepts/visit-2-years-post-randomisation
- concepts/visit-2-plus-years-post-randomisation
- concepts/visit-throughout-the-study
question: At which visit?
rule: The value is the column of the schedules of activities (pp. 17-18) whose time point the statement's place prints, or
  the column at which the schedule marks the statement's activity; a statement whose place prints several time points is placed
  at each; one that prints a time no column names, or an event rather than a time, is unplaced. The values are in the order
  the protocol runs through them; the columns marked "(pre- or post)" recur in the neoadjuvant and the postoperative phase.
proposed_by: agent
views:
- view: views/foxtrot-8.0
  status: proposed
  since: '2026-12-15'
placements:
  statements/foxtrot-correct-anaemia-by-transfusion:
    place:
    - concepts/visit-prior-to-1st-treatment-cycle
    - concepts/visit-before-surgery
    rationale: '"prior to surgery and chemotherapy": before the first cycle in Arms A and B, before surgery in Arm C.'
  statements/foxtrot-book-resection-surgery:
    place: concepts/visit-prior-to-1st-treatment-cycle
    rationale: '"At the time of starting treatment".'
  statements/foxtrot-start-postoperative-chemotherapy:
    place: concepts/visit-before-1st-post-op-chemotherapy
    rationale: '"Following surgery … start postoperative chemotherapy".'
  statements/foxtrot-radiological-assessment:
    place: concepts/visit-prior-to-patient-entry
    rationale: The first schedule marks "Radiological staging" prior to patient entry.
  statements/foxtrot-record-surgical-morbidity:
    place: concepts/visit-after-surgery
    rationale: The schedule marks it after surgery; the text says intra-operatively, its footnote a also at discharge.
  statements/foxtrot-record-post-operative-complications:
    place: concepts/visit-after-surgery
    rationale: '"on the hospital discharge form".'
  statements/foxtrot-record-chemotherapy-toxicity: concepts/visit-after-each-6-week-treatment-cycle
  statements/foxtrot-quality-of-life-forms:
  - concepts/visit-before-surgery
  - concepts/visit-before-1st-post-op-chemotherapy
  - concepts/visit-1-year-post-randomisation
  statements/foxtrot-annual-follow-up-forms:
  - concepts/visit-1-year-post-randomisation
  - concepts/visit-2-plus-years-post-randomisation
  statements/foxtrot-biomarker-analysis:
    place: concepts/visit-after-surgery
    rationale: Its footnote b marks the Histopathology row, marked after surgery.
  statements/foxtrot-regular-clinical-follow-up: concepts/visit-clinical-follow-up-visit
  statements/foxtrot-cea-every-6-months:
    place:
    - concepts/visit-clinical-follow-up-visit
    - concepts/visit-1-year-post-randomisation
    - concepts/visit-2-years-post-randomisation
    rationale: The second schedule marks CEA at clinical follow-up, 1 year and 2 years post randomisation.
  statements/foxtrot-abdominal-ct-annually:
    place:
    - concepts/visit-clinical-follow-up-visit
    - concepts/visit-2-years-post-randomisation
    rationale: The second schedule marks CT scan at clinical follow-up and 2 years post randomisation (and prior to entry).
  statements/foxtrot-full-investigation-at-2-years: concepts/visit-2-years-post-randomisation
  statements/foxtrot-colonoscopy-optional-after-full-bowel-examination: concepts/visit-2-years-post-randomisation
---

# Visit

axis `axes/foxtrot-visit`

- values: [prior to patient entry](../concepts/visit-prior-to-patient-entry.md), [prior to 1st treatment cycle (pre- or post)](../concepts/visit-prior-to-1st-treatment-cycle.md), [after each 6-week treatment cycle (pre- or post)](../concepts/visit-after-each-6-week-treatment-cycle.md), [prior to subsequent treatment cycles](../concepts/visit-prior-to-subsequent-treatment-cycles.md), [before surgery](../concepts/visit-before-surgery.md), [after surgery](../concepts/visit-after-surgery.md), [before 1st post-op chemotherapy](../concepts/visit-before-1st-post-op-chemotherapy.md), [clinical follow-up](../concepts/visit-clinical-follow-up-visit.md), [1 year post randomisation](../concepts/visit-1-year-post-randomisation.md), [2 years post randomisation](../concepts/visit-2-years-post-randomisation.md), [2+ years post randomisation](../concepts/visit-2-plus-years-post-randomisation.md), [throughout the course of the study](../concepts/visit-throughout-the-study.md)
- views.view: [views/foxtrot-8.0](../views/foxtrot-8.0.md)
- placements: [Correct anaemia by transfusion before treatment](../statements/foxtrot-correct-anaemia-by-transfusion.md), [Book surgery for day 52 (before day 70)](../statements/foxtrot-book-resection-surgery.md), [Post-op chemotherapy from week 4, preferably 4–8](../statements/foxtrot-start-postoperative-chemotherapy.md), [Radiological assessment (Appendix B)](../statements/foxtrot-radiological-assessment.md), [Record surgical morbidity](../statements/foxtrot-record-surgical-morbidity.md), [Record post-operative complications](../statements/foxtrot-record-post-operative-complications.md), [Quality of life forms](../statements/foxtrot-quality-of-life-forms.md), [before surgery](../concepts/visit-before-surgery.md), [before 1st post-op chemotherapy](../concepts/visit-before-1st-post-op-chemotherapy.md), [1 year post randomisation](../concepts/visit-1-year-post-randomisation.md), [Annual follow-up forms](../statements/foxtrot-annual-follow-up-forms.md), [2+ years post randomisation](../concepts/visit-2-plus-years-post-randomisation.md), [Biomarker analysis of blood and tumour tissue](../statements/foxtrot-biomarker-analysis.md), [CEA every 6 months](../statements/foxtrot-cea-every-6-months.md), [Abdominal CT annually for 3 years](../statements/foxtrot-abdominal-ct-annually.md)
- placements.place: [prior to 1st treatment cycle (pre- or post)](../concepts/visit-prior-to-1st-treatment-cycle.md), [before surgery](../concepts/visit-before-surgery.md), [before 1st post-op chemotherapy](../concepts/visit-before-1st-post-op-chemotherapy.md), [prior to patient entry](../concepts/visit-prior-to-patient-entry.md), [after surgery](../concepts/visit-after-surgery.md), [clinical follow-up](../concepts/visit-clinical-follow-up-visit.md), [1 year post randomisation](../concepts/visit-1-year-post-randomisation.md), [2 years post randomisation](../concepts/visit-2-years-post-randomisation.md)
- placements: [Record chemotherapy toxicity](../statements/foxtrot-record-chemotherapy-toxicity.md) → [after each 6-week treatment cycle (pre- or post)](../concepts/visit-after-each-6-week-treatment-cycle.md)
- placements: [Regular clinical follow-up as per usual practice](../statements/foxtrot-regular-clinical-follow-up.md) → [clinical follow-up](../concepts/visit-clinical-follow-up-visit.md)
- placements: [Full investigation for recurrence at 2 years](../statements/foxtrot-full-investigation-at-2-years.md) → [2 years post randomisation](../concepts/visit-2-years-post-randomisation.md)
- placements: [Colonoscopy optional after full bowel examination](../statements/foxtrot-colonoscopy-optional-after-full-bowel-examination.md) → [2 years post randomisation](../concepts/visit-2-years-post-randomisation.md)
