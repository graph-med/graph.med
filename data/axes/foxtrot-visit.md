---
# The time points of the FOxTROT protocol as an ordered statement dimension (spec §5.2 "The tree", §4.1), proposed by
# card #458 and asserted for the view by it. The order of `values` is the order the protocol runs through them.
id: axes/foxtrot-visit
type: axis
lang: en
label: Visit and phase
short_label: Visit
carrier: dimension
slot: visit
values:
- concepts/trial-phase-entry
- concepts/trial-phase-chemotherapy
- concepts/trial-phase-neoadjuvant-treatment
- concepts/trial-phase-before-surgery
- concepts/trial-phase-surgery
- concepts/trial-phase-after-surgery
- concepts/trial-phase-post-operative-treatment
- concepts/trial-phase-follow-up
- concepts/trial-phase-throughout
question: At which point of the trial?
rule: 'The value is the point of the trial at which the place a statement rests on has the action done: the visit the head
  of its schedule column names, or the time its sentence prints. Screening and entry runs until the first treatment, the
  allocation and what is arranged at it included. A column that names a cycle "pre- or post" and a sentence on the whole
  course take chemotherapy, pre- or post-operative; one on the first six weeks of Arms A and B alone neoadjuvant treatment;
  one on the course after the operation post-operative treatment. "After surgery" also takes the work on the resection specimen.
  Follow-up is clinical follow-up and the time points counted from randomisation. What holds at whatever point it occurs
  - safety reporting, pregnancy, withdrawal - or spans the whole course of an arm takes throughout the study. Where the
  place names no time and its paragraph gives none, the statement has no value. A value read from a paragraph or a heading
  rather than the sentence carries a rationale.'
proposed_by: maintainer
views:
- view: views/foxtrot-8.0
  status: asserted
  since: '2026-12-23'
placements:
  statements/foxtrot-answer-all-telephone-questions: concepts/trial-phase-entry
  statements/foxtrot-arrange-date-of-the-initial-treatment: concepts/trial-phase-entry
  statements/foxtrot-ask-the-optional-panitumumab-question: concepts/trial-phase-entry
  statements/foxtrot-blood-test-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-clinical-evaluations-and-physical-examination-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-collect-the-research-blood-sample:
    place: concepts/trial-phase-entry
    rationale: '"prior to treatment if the patient has consented for this at trial entry" (p. 16): after entry and before
      the first treatment, whichever arm.'
  statements/foxtrot-colonoscopy-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-consent-for-ras-testing-at-the-first-visit: concepts/trial-phase-entry
  statements/foxtrot-correct-anaemia-by-transfusion:
    place: concepts/trial-phase-entry
    rationale: '"prior to surgery and chemotherapy" (p. 12), so before either initial treatment.'
  statements/foxtrot-ct-scan-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-decide-regimen-and-duration-before-randomisation: concepts/trial-phase-entry
  statements/foxtrot-delegate-the-consent-process: concepts/trial-phase-entry
  statements/foxtrot-document-the-delegation-of-consent: concepts/trial-phase-entry
  statements/foxtrot-ecg-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-eligibility-confirmed-by-a-doctor: concepts/trial-phase-entry
  statements/foxtrot-enter-patients-by-telephone-or-internet: concepts/trial-phase-entry
  statements/foxtrot-fax-ras-consent-form-to-pathology: concepts/trial-phase-entry
  statements/foxtrot-file-the-signed-consent-forms: concepts/trial-phase-entry
  statements/foxtrot-give-the-patient-card: concepts/trial-phase-entry
  statements/foxtrot-informed-consent-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-label-the-blood-sample-without-the-name:
    place: concepts/trial-phase-entry
    rationale: The blood sample of the sentence before is taken prior to treatment.
  statements/foxtrot-medical-history-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-no-oral-contrast-in-obstructed-patients: concepts/trial-phase-entry
  statements/foxtrot-notify-the-gp:
    place: concepts/trial-phase-entry
    rationale: Printed in the paragraph that begins "At time of trial entry" (p. 14).
  statements/foxtrot-nurse-coordinates-consent-for-the-study: concepts/trial-phase-entry
  statements/foxtrot-nurse-coordinates-trial-information: concepts/trial-phase-entry
  statements/foxtrot-radiological-staging-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-randomise-between-panitumumab-and-control: concepts/trial-phase-entry
  statements/foxtrot-randomise-between-pre-plus-post-and-post-operative-chemotherapy: concepts/trial-phase-entry
  statements/foxtrot-randomise-just-between-arms-a-and-c: concepts/trial-phase-entry
  statements/foxtrot-randomise-once-staged-and-consented: concepts/trial-phase-entry
  statements/foxtrot-ras-mutant-tumours-are-allocated-arm-a: concepts/trial-phase-entry
  statements/foxtrot-ras-testing-for-the-panitumumab-randomisation: concepts/trial-phase-entry
  statements/foxtrot-refer-to-the-oncology-clinic: concepts/trial-phase-entry
  statements/foxtrot-seal-and-send-the-blood-sample:
    place: concepts/trial-phase-entry
    rationale: The blood sample of the sentence before is taken prior to treatment.
  statements/foxtrot-staging-ct-of-abdomen-and-pelvis: concepts/trial-phase-entry
  statements/foxtrot-start-initial-treatment-within-two-weeks:
    place: concepts/trial-phase-entry
    rationale: The time counts from randomisation and holds for either initial treatment, chemotherapy or surgery, so no
      later value covers it.
  statements/foxtrot-start-ras-testing-early: concepts/trial-phase-entry
  statements/foxtrot-study-office-informs-of-the-panitumumab-allocation: concepts/trial-phase-entry
  statements/foxtrot-surgeon-oncologist-or-nurse-may-randomise: concepts/trial-phase-entry
  statements/foxtrot-time-to-consider-participation: concepts/trial-phase-entry
  statements/foxtrot-transfer-tissue-for-the-ras-test: concepts/trial-phase-entry
  statements/foxtrot-vital-signs-prior-to-patient-entry: concepts/trial-phase-entry
  statements/foxtrot-blood-test-prior-to-1st-treatment-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-blood-test-prior-to-subsequent-treatment-cycles: concepts/trial-phase-chemotherapy
  statements/foxtrot-clinical-evaluations-and-physical-examination-prior-to-1st-treatment-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-concomitant-medication-prior-to-1st-treatment-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-concomitant-medication-prior-to-subsequent-treatment-cycles: concepts/trial-phase-chemotherapy
  statements/foxtrot-dose-reduction-when-crossing-to-oxcap: concepts/trial-phase-chemotherapy
  statements/foxtrot-first-oxmdg-cycle-as-an-in-patient: concepts/trial-phase-chemotherapy
  statements/foxtrot-no-crossing-over-of-regimens: concepts/trial-phase-chemotherapy
  statements/foxtrot-no-oxcap-with-panitumumab-randomisation: concepts/trial-phase-chemotherapy
  statements/foxtrot-no-venous-access-for-oxcap: concepts/trial-phase-chemotherapy
  statements/foxtrot-option-of-a-12-week-course: concepts/trial-phase-chemotherapy
  statements/foxtrot-oxcap-as-a-day-case: concepts/trial-phase-chemotherapy
  statements/foxtrot-oxcap-may-be-substituted: concepts/trial-phase-chemotherapy
  statements/foxtrot-oxcap-only-if-not-eligible-for-the-panitumumab-randomisation: concepts/trial-phase-chemotherapy
  statements/foxtrot-oxmdg-also-without-panitumumab: concepts/trial-phase-chemotherapy
  statements/foxtrot-oxmdg-as-a-day-case-by-a-line: concepts/trial-phase-chemotherapy
  statements/foxtrot-pregnancy-test-prior-to-1st-treatment-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-recommended-regimen-24-weeks-oxmdg: concepts/trial-phase-chemotherapy
  statements/foxtrot-record-toxicities-on-the-chemotherapy-form: concepts/trial-phase-chemotherapy
  statements/foxtrot-recording-chemotherapy-toxicity-after-each-6-week-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-same-regimen-before-and-after-surgery: concepts/trial-phase-chemotherapy
  statements/foxtrot-split-12-weeks-before-and-after-surgery: concepts/trial-phase-chemotherapy
  statements/foxtrot-split-24-weeks-before-and-after-surgery: concepts/trial-phase-chemotherapy
  statements/foxtrot-vital-signs-prior-to-1st-treatment-cycle: concepts/trial-phase-chemotherapy
  statements/foxtrot-book-surgery-52-days-after-start-of-treatment:
    place: concepts/trial-phase-neoadjuvant-treatment
    rationale: The booking is made "At the time of starting treatment" (p. 15); the operation it books lies later.
  statements/foxtrot-complete-neoadjuvant-treatment-as-planned: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-contact-amgen-for-resupply:
    place: concepts/trial-phase-neoadjuvant-treatment
    rationale: Panitumumab is given in the neoadjuvant phase alone (p. 15).
  statements/foxtrot-ensure-panitumumab-supply:
    place: concepts/trial-phase-neoadjuvant-treatment
    rationale: Panitumumab is given in the neoadjuvant phase alone (p. 15).
  statements/foxtrot-final-day-of-neoadjuvant-chemotherapy: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-neoadjuvant-treatment-for-six-weeks: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-notify-the-office-of-a-contraindication: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-panitumumab-with-the-first-6-weeks: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-put-surgery-back-after-a-delay: concepts/trial-phase-neoadjuvant-treatment
  statements/foxtrot-blood-test-before-surgery: concepts/trial-phase-before-surgery
  statements/foxtrot-clinical-evaluations-and-physical-examination-before-surgery: concepts/trial-phase-before-surgery
  statements/foxtrot-completing-quality-of-life-forms-before-surgery: concepts/trial-phase-before-surgery
  statements/foxtrot-nurse-coordinates-transition-to-surgery:
    place: concepts/trial-phase-before-surgery
    rationale: The transition from chemotherapy to surgery lies before the operation; the place names no visit.
  statements/foxtrot-elective-resection-by-a-colorectal-specialist: concepts/trial-phase-surgery
  statements/foxtrot-fill-out-operative-and-discharge-proforma: concepts/trial-phase-surgery
  statements/foxtrot-record-surgical-morbidity-intra-operatively: concepts/trial-phase-surgery
  statements/foxtrot-additional-blocks-from-the-resection:
    place: concepts/trial-phase-after-surgery
    rationale: '"from the resection" (p. 16).'
  statements/foxtrot-analyse-blood-and-tumour-tissue-for-biomarkers:
    place: concepts/trial-phase-after-surgery
    rationale: Footnote b on the histopathology, which the schedule marks after surgery (p. 17).
  statements/foxtrot-assess-quality-of-surgery-with-pathology-forms:
    place: concepts/trial-phase-after-surgery
    rationale: It evaluates the resection specimen (heading "Histological evaluation of resection specimen", p. 17).
  statements/foxtrot-clinical-evaluations-and-physical-examination-after-surgery: concepts/trial-phase-after-surgery
  statements/foxtrot-collect-standard-pathology-data:
    place: concepts/trial-phase-after-surgery
    rationale: It evaluates the resection specimen (heading "Histological evaluation of resection specimen", p. 17).
  statements/foxtrot-concomitant-medication-after-surgery: concepts/trial-phase-after-surgery
  statements/foxtrot-grade-mesocolon-resection-quality:
    place: concepts/trial-phase-after-surgery
    rationale: It evaluates the resection specimen (heading "Histological evaluation of resection specimen", p. 17).
  statements/foxtrot-histopathology-after-surgery: concepts/trial-phase-after-surgery
  statements/foxtrot-label-the-blocks-without-the-name:
    place: concepts/trial-phase-after-surgery
    rationale: As the blocks they label.
  statements/foxtrot-obtain-ffpe-tumour-blocks:
    place: concepts/trial-phase-after-surgery
    rationale: Three of the four blocks come from the resection, so the set is complete only after surgery.
  statements/foxtrot-photographs-of-the-specimens:
    place: concepts/trial-phase-after-surgery
    rationale: It evaluates the resection specimen (heading "Histological evaluation of resection specimen", p. 17).
  statements/foxtrot-record-post-operative-complications:
    place: concepts/trial-phase-after-surgery
    rationale: Recorded "on the hospital discharge form" (p. 17), at discharge after surgery.
  statements/foxtrot-recording-surgical-morbidity-after-surgery: concepts/trial-phase-after-surgery
  statements/foxtrot-send-histology-slides-for-scanning:
    place: concepts/trial-phase-after-surgery
    rationale: It evaluates the resection specimen (heading "Histological evaluation of resection specimen", p. 17).
  statements/foxtrot-send-the-blocks-to-the-study-office:
    place: concepts/trial-phase-after-surgery
    rationale: As the blocks they send.
  statements/foxtrot-unstained-sections-instead-of-blocks:
    place: concepts/trial-phase-after-surgery
    rationale: '"from both the biopsy and the resection" (p. 16).'
  statements/foxtrot-vital-signs-after-surgery: concepts/trial-phase-after-surgery
  statements/foxtrot-12-weeks-post-operative-chemotherapy: concepts/trial-phase-post-operative-treatment
  statements/foxtrot-24-weeks-post-operative-chemotherapy: concepts/trial-phase-post-operative-treatment
  statements/foxtrot-completing-quality-of-life-forms-before-1st-post-op-chemotherapy: concepts/trial-phase-post-operative-treatment
  statements/foxtrot-later-start-with-ongoing-surgical-complications: concepts/trial-phase-post-operative-treatment
  statements/foxtrot-start-postoperative-chemotherapy-4-to-8-weeks-after-surgery: concepts/trial-phase-post-operative-treatment
  statements/foxtrot-abdominal-ct-annually: concepts/trial-phase-follow-up
  statements/foxtrot-annual-follow-up-1-year-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-annual-follow-up-2-plus-years-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-blood-test-at-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-cea-assessment-1-year-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-cea-assessment-2-yrs-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-cea-assessment-at-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-cea-every-6-months: concepts/trial-phase-follow-up
  statements/foxtrot-clinical-evaluations-and-physical-examination-2-yrs-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-clinical-evaluations-and-physical-examination-at-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-colonoscopy-2-yrs-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-completing-quality-of-life-forms-1-year-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-concomitant-medication-2-yrs-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-concomitant-medication-at-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-ct-scan-2-yrs-post-rand: concepts/trial-phase-follow-up
  statements/foxtrot-ct-scan-at-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-full-investigation-at-2-years: concepts/trial-phase-follow-up
  statements/foxtrot-investigations-after-3-years: concepts/trial-phase-follow-up
  statements/foxtrot-regular-clinical-follow-up: concepts/trial-phase-follow-up
  statements/foxtrot-supplement-with-national-records:
    place: concepts/trial-phase-follow-up
    rationale: '"to ensure long-term follow-up" (p. 17).'
  statements/foxtrot-arm-a-treatment-course: concepts/trial-phase-throughout
  statements/foxtrot-arm-b-treatment-course: concepts/trial-phase-throughout
  statements/foxtrot-arm-c-treatment-course: concepts/trial-phase-throughout
  statements/foxtrot-ask-about-registry-data: concepts/trial-phase-throughout
  statements/foxtrot-causality-is-assessed-by-a-doctor: concepts/trial-phase-throughout
  statements/foxtrot-chief-investigator-assigns-causality: concepts/trial-phase-throughout
  statements/foxtrot-chief-investigator-may-comment-on-the-assessment: concepts/trial-phase-throughout
  statements/foxtrot-chief-investigator-may-request-information: concepts/trial-phase-throughout
  statements/foxtrot-chief-investigator-reviews-all-saes: concepts/trial-phase-throughout
  statements/foxtrot-collect-saes-until-60-days-after-treatment: concepts/trial-phase-throughout
  statements/foxtrot-collect-the-information-on-each-sae: concepts/trial-phase-throughout
  statements/foxtrot-confirm-use-of-standard-follow-up-data: concepts/trial-phase-throughout
  statements/foxtrot-data-use-after-complete-withdrawal: concepts/trial-phase-throughout
  statements/foxtrot-document-a-withdrawal-in-the-notes: concepts/trial-phase-throughout
  statements/foxtrot-fax-the-sae-form-within-24-hours: concepts/trial-phase-throughout
  statements/foxtrot-follow-up-pregnancies-for-outcome: concepts/trial-phase-throughout
  statements/foxtrot-follow-up-saes-until-the-final-outcome: concepts/trial-phase-throughout
  statements/foxtrot-inform-the-trial-office-of-a-withdrawal: concepts/trial-phase-throughout
  statements/foxtrot-initial-sae-report-without-a-doctor: concepts/trial-phase-throughout
  statements/foxtrot-investigator-assigns-causality-before-reporting: concepts/trial-phase-throughout
  statements/foxtrot-investigator-judges-seriousness-and-causality: concepts/trial-phase-throughout
  statements/foxtrot-keep-the-patient-card-at-all-times: concepts/trial-phase-throughout
  statements/foxtrot-local-assessment-is-not-over-ruled: concepts/trial-phase-throughout
  statements/foxtrot-medical-assessment-after-an-initial-sae-report: concepts/trial-phase-throughout
  statements/foxtrot-monitor-adverse-events: concepts/trial-phase-throughout
  statements/foxtrot-no-site-report-to-mhra-or-main-rec: concepts/trial-phase-throughout
  statements/foxtrot-notify-investigators-of-susars: concepts/trial-phase-throughout
  statements/foxtrot-participants-report-pregnancies: concepts/trial-phase-throughout
  statements/foxtrot-patients-may-withdraw-at-any-time: concepts/trial-phase-throughout
  statements/foxtrot-protocol-follow-up-after-withdrawal-from-treatment: concepts/trial-phase-throughout
  statements/foxtrot-provide-follow-up-information-on-saes: concepts/trial-phase-throughout
  statements/foxtrot-provide-post-mortem-findings: concepts/trial-phase-throughout
  statements/foxtrot-record-saes-on-the-sae-form: concepts/trial-phase-throughout
  statements/foxtrot-record-trial-data-on-crfs:
    place: concepts/trial-phase-throughout
    rationale: The sentence opens the assessment schedule and holds at every visit (p. 17).
  statements/foxtrot-report-a-new-condition-behind-a-procedure: concepts/trial-phase-throughout
  statements/foxtrot-report-pregnancy-outcomes-that-are-saes: concepts/trial-phase-throughout
  statements/foxtrot-report-saes-to-local-committees: concepts/trial-phase-throughout
  statements/foxtrot-report-saes-to-the-host-institution: concepts/trial-phase-throughout
  statements/foxtrot-report-susars-to-the-authorities: concepts/trial-phase-throughout
  statements/foxtrot-request-follow-up-information-on-a-susar: concepts/trial-phase-throughout
  statements/foxtrot-sae-form-for-death-from-disease-progression: concepts/trial-phase-throughout
  statements/foxtrot-send-susar-follow-up-to-the-authorities: concepts/trial-phase-throughout
  statements/foxtrot-standard-follow-up-after-withdrawal-from-follow-up: concepts/trial-phase-throughout
  statements/foxtrot-submit-trial-data-to-the-study-office:
    place: concepts/trial-phase-throughout
    rationale: The sentence opens the assessment schedule and holds at every visit (p. 17).
  statements/foxtrot-supplementary-investigations-of-saes: concepts/trial-phase-throughout
  statements/foxtrot-urgent-review-of-susars: concepts/trial-phase-throughout
  statements/foxtrot-use-the-current-product-information: concepts/trial-phase-throughout
  statements/foxtrot-withdraw-participants-who-become-pregnant:
    place: concepts/trial-phase-throughout
    rationale: A pregnancy may occur at any time of the trial participation period (p. 18).
  statements/foxtrot-yellow-card-for-other-licensed-drugs: concepts/trial-phase-throughout
---

# Visit and phase

axis `axes/foxtrot-visit`

- values: [screening and entry](../concepts/trial-phase-entry.md), [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md), [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md), [before surgery](../concepts/trial-phase-before-surgery.md), [surgery](../concepts/trial-phase-surgery.md), [after surgery](../concepts/trial-phase-after-surgery.md), [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md), [follow-up](../concepts/trial-phase-follow-up.md), [throughout the study](../concepts/trial-phase-throughout.md)
- views.view: [views/foxtrot-8.0](../views/foxtrot-8.0.md)
- placements: [Randomising: answer all the telephone questions](../statements/foxtrot-answer-all-telephone-questions.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Arrange the date of surgery or of chemotherapy](../statements/foxtrot-arrange-date-of-the-initial-treatment.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Consent: the optional question on panitumumab](../statements/foxtrot-ask-the-optional-panitumumab-question.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Blood test prior to patient entry](../statements/foxtrot-blood-test-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Clinical, physical examination prior to patient entry](../statements/foxtrot-clinical-evaluations-and-physical-examination-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Research blood sample (20 ml EDTA) prior to treatment](../statements/foxtrot-collect-the-research-blood-sample.md), [Correct anaemia by transfusion before treatment](../statements/foxtrot-correct-anaemia-by-transfusion.md), [Blood sample: initials, number, birth date, no name](../statements/foxtrot-label-the-blood-sample-without-the-name.md), [The patient's GP should be notified that they are in FOxTROT.](../statements/foxtrot-notify-the-gp.md), [Seal and send the blood sample in the safe box](../statements/foxtrot-seal-and-send-the-blood-sample.md), [Initial treatment within two weeks of randomisation](../statements/foxtrot-start-initial-treatment-within-two-weeks.md), [Book surgery 52 days after start, before 70 days](../statements/foxtrot-book-surgery-52-days-after-start-of-treatment.md), [Supply not adequate: site contacts Amgen](../statements/foxtrot-contact-amgen-for-resupply.md), [Site ensures adequate panitumumab supplies](../statements/foxtrot-ensure-panitumumab-supply.md), [Research nurse: transition from chemotherapy to surgery](../statements/foxtrot-nurse-coordinates-transition-to-surgery.md), [Sites may take additional blocks from the resection](../statements/foxtrot-additional-blocks-from-the-resection.md), [Analyse blood and tumour tissue for biomarkers](../statements/foxtrot-analyse-blood-and-tumour-tissue-for-biomarkers.md), [Quality of surgery by adapted pathology forms](../statements/foxtrot-assess-quality-of-surgery-with-pathology-forms.md), [Standard data on pathology and response](../statements/foxtrot-collect-standard-pathology-data.md), [Mesocolon resection: good, intermediate or poor](../statements/foxtrot-grade-mesocolon-resection-quality.md), [Tissue blocks: initials, number, birth date, no name](../statements/foxtrot-label-the-blocks-without-the-name.md), [FFPE blocks: one from biopsy, three from resection](../statements/foxtrot-obtain-ffpe-tumour-blocks.md), [Photographs of the specimens are collected for central review.](../statements/foxtrot-photographs-of-the-specimens.md), [Post-operative complications on the discharge form](../statements/foxtrot-record-post-operative-complications.md), [Send H&E slides, originals or copies, for scanning](../statements/foxtrot-send-histology-slides-for-scanning.md), [Send blocks and pathology report to the study office](../statements/foxtrot-send-the-blocks-to-the-study-office.md), [20 unstained sections are possible instead of blocks](../statements/foxtrot-unstained-sections-instead-of-blocks.md), [Supplement with mortality records and episodes statistics](../statements/foxtrot-supplement-with-national-records.md), [Record trial data on Case Report Forms (CRFs)](../statements/foxtrot-record-trial-data-on-crfs.md), [Submit trial data to the FOxTROT Study office](../statements/foxtrot-submit-trial-data-to-the-study-office.md), [Pregnancy: immediate withdrawal from trial treatment](../statements/foxtrot-withdraw-participants-who-become-pregnant.md)
- placements.place: [screening and entry](../concepts/trial-phase-entry.md), [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md), [before surgery](../concepts/trial-phase-before-surgery.md), [after surgery](../concepts/trial-phase-after-surgery.md), [follow-up](../concepts/trial-phase-follow-up.md), [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Colonoscopy prior to patient entry](../statements/foxtrot-colonoscopy-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Consent for RAS testing at the first visit](../statements/foxtrot-consent-for-ras-testing-at-the-first-visit.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [CT scan prior to patient entry](../statements/foxtrot-ct-scan-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Decide on OxCap or 12 weeks before randomisation](../statements/foxtrot-decide-regimen-and-duration-before-randomisation.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Consent process may be delegated to another doctor](../statements/foxtrot-delegate-the-consent-process.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Document the delegation on the Signature Log](../statements/foxtrot-document-the-delegation-of-consent.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [ECG prior to patient entry](../statements/foxtrot-ecg-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Eligibility confirmed by a medically qualified doctor](../statements/foxtrot-eligibility-confirmed-by-a-doctor.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Enter the patient by telephone or internet](../statements/foxtrot-enter-patients-by-telephone-or-internet.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Fax the RAS consent form to pathology](../statements/foxtrot-fax-ras-consent-form-to-pathology.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [File and distribute the signed consent forms](../statements/foxtrot-file-the-signed-consent-forms.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Give the patient the FOxTROT patient card](../statements/foxtrot-give-the-patient-card.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Informed consent prior to patient entry](../statements/foxtrot-informed-consent-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Medical history prior to patient entry](../statements/foxtrot-medical-history-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Oral contrast is not required in obstructed patients.](../statements/foxtrot-no-oral-contrast-in-obstructed-patients.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Research nurse: part in consent for the main study](../statements/foxtrot-nurse-coordinates-consent-for-the-study.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Research nurse: coordinate the trial information](../statements/foxtrot-nurse-coordinates-trial-information.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Radiological staging prior to patient entry](../statements/foxtrot-radiological-staging-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [RAS-wildtype: randomise 1:1, panitumumab or control](../statements/foxtrot-randomise-between-panitumumab-and-control.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Randomise 2:1: pre- plus post-operative or post-operative](../statements/foxtrot-randomise-between-pre-plus-post-and-post-operative-chemotherapy.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [No panitumumab randomisation: randomise between A and C](../statements/foxtrot-randomise-just-between-arms-a-and-c.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Randomise once staging and consent are there](../statements/foxtrot-randomise-once-staged-and-consented.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [RAS-mutant: Arm A](../statements/foxtrot-ras-mutant-tumours-are-allocated-arm-a.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Panitumumab randomisation: RAS testing is mandatory](../statements/foxtrot-ras-testing-for-the-panitumumab-randomisation.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Potentially suitable: refer to the oncology clinic](../statements/foxtrot-refer-to-the-oncology-clinic.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Staging CT, abdomen and pelvis, with IV contrast](../statements/foxtrot-staging-ct-of-abdomen-and-pelvis.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [RAS testing can start before consent to the trial](../statements/foxtrot-start-ras-testing-early.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Study Office informs of the panitumumab allocation](../statements/foxtrot-study-office-informs-of-the-panitumumab-allocation.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Surgeon, oncologist or nurse may randomise](../statements/foxtrot-surgeon-oncologist-or-nurse-may-randomise.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Sufficient time to consider participation](../statements/foxtrot-time-to-consider-participation.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Transfer the biopsy tissue for the RAS test](../statements/foxtrot-transfer-tissue-for-the-ras-test.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Vital signs prior to patient entry](../statements/foxtrot-vital-signs-prior-to-patient-entry.md) → [screening and entry](../concepts/trial-phase-entry.md)
- placements: [Blood test prior to 1st treatment cycle (pre- or post)](../statements/foxtrot-blood-test-prior-to-1st-treatment-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Blood test prior to subsequent treatment cycles](../statements/foxtrot-blood-test-prior-to-subsequent-treatment-cycles.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Clinical, physical examination prior to 1st cycle](../statements/foxtrot-clinical-evaluations-and-physical-examination-prior-to-1st-treatment-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Concomitant medication prior to 1st cycle](../statements/foxtrot-concomitant-medication-prior-to-1st-treatment-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Concomitant medication prior to subsequent treatment cycles](../statements/foxtrot-concomitant-medication-prior-to-subsequent-treatment-cycles.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Crossing from OxMdG to OxCap: reduce the dose](../statements/foxtrot-dose-reduction-when-crossing-to-oxcap.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Line would delay OxMdG: first cycle as an in-patient](../statements/foxtrot-first-oxmdg-cycle-as-an-in-patient.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [No crossing over of regimens without compelling reason](../statements/foxtrot-no-crossing-over-of-regimens.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [No OxCap if randomised for panitumumab](../statements/foxtrot-no-oxcap-with-panitumumab-randomisation.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [OxCap does not require indwelling venous access.](../statements/foxtrot-no-venous-access-for-oxcap.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Clinicians can opt for a 12-week course (FOxTROT lite)](../statements/foxtrot-option-of-a-12-week-course.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [OxCap is given on a day-case basis.](../statements/foxtrot-oxcap-as-a-day-case.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Not in the panitumumab randomisation: OxCap may be used](../statements/foxtrot-oxcap-may-be-substituted.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [OxCap only if not eligible for panitumumab randomisation](../statements/foxtrot-oxcap-only-if-not-eligible-for-the-panitumumab-randomisation.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [OxMdG even if randomised to no panitumumab](../statements/foxtrot-oxmdg-also-without-panitumumab.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [OxMdG: day case, PICC or Hickman line](../statements/foxtrot-oxmdg-as-a-day-case-by-a-line.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Pregnancy test prior to 1st treatment cycle (pre- or post)](../statements/foxtrot-pregnancy-test-prior-to-1st-treatment-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Standard regimen: 24 weeks of OxMdG](../statements/foxtrot-recommended-regimen-24-weeks-oxmdg.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Record all toxicities on the Chemotherapy Form](../statements/foxtrot-record-toxicities-on-the-chemotherapy-form.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Record chemotherapy toxicity after each 6-week cycle](../statements/foxtrot-recording-chemotherapy-toxicity-after-each-6-week-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Same regimen before and after surgery](../statements/foxtrot-same-regimen-before-and-after-surgery.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [12-week course: 6 weeks pre-op, 6 weeks post-op](../statements/foxtrot-split-12-weeks-before-and-after-surgery.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [24-week course: 6 weeks pre-op, 18 weeks post-op](../statements/foxtrot-split-24-weeks-before-and-after-surgery.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Vital signs prior to 1st treatment cycle (pre- or post)](../statements/foxtrot-vital-signs-prior-to-1st-treatment-cycle.md) → [chemotherapy, pre- or post-operative](../concepts/trial-phase-chemotherapy.md)
- placements: [Complete neoadjuvant treatment on time and as planned](../statements/foxtrot-complete-neoadjuvant-treatment-as-planned.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Last chemotherapy: 31 days after start, OxCap 37](../statements/foxtrot-final-day-of-neoadjuvant-chemotherapy.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Neoadjuvant treatment for six weeks](../statements/foxtrot-neoadjuvant-treatment-for-six-weeks.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Contraindication develops: notify the FOxTROT office](../statements/foxtrot-notify-the-office-of-a-contraindication.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Panitumumab with the first 6 weeks of chemotherapy](../statements/foxtrot-panitumumab-with-the-first-6-weeks.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Delay during chemotherapy: put surgery back](../statements/foxtrot-put-surgery-back-after-a-delay.md) → [neoadjuvant treatment](../concepts/trial-phase-neoadjuvant-treatment.md)
- placements: [Blood test before surgery](../statements/foxtrot-blood-test-before-surgery.md) → [before surgery](../concepts/trial-phase-before-surgery.md)
- placements: [Clinical evaluations, physical examination before surgery](../statements/foxtrot-clinical-evaluations-and-physical-examination-before-surgery.md) → [before surgery](../concepts/trial-phase-before-surgery.md)
- placements: [Quality of life forms before surgery](../statements/foxtrot-completing-quality-of-life-forms-before-surgery.md) → [before surgery](../concepts/trial-phase-before-surgery.md)
- placements: [Elective resection by a colorectal specialist](../statements/foxtrot-elective-resection-by-a-colorectal-specialist.md) → [surgery](../concepts/trial-phase-surgery.md)
- placements: [Surgical team: operative and discharge proforma](../statements/foxtrot-fill-out-operative-and-discharge-proforma.md) → [surgery](../concepts/trial-phase-surgery.md)
- placements: [Record surgical morbidity intra-operatively](../statements/foxtrot-record-surgical-morbidity-intra-operatively.md) → [surgery](../concepts/trial-phase-surgery.md)
- placements: [Clinical evaluations, physical examination after surgery](../statements/foxtrot-clinical-evaluations-and-physical-examination-after-surgery.md) → [after surgery](../concepts/trial-phase-after-surgery.md)
- placements: [Concomitant medication after surgery](../statements/foxtrot-concomitant-medication-after-surgery.md) → [after surgery](../concepts/trial-phase-after-surgery.md)
- placements: [Histopathology after surgery](../statements/foxtrot-histopathology-after-surgery.md) → [after surgery](../concepts/trial-phase-after-surgery.md)
- placements: [Record surgical morbidity after surgery](../statements/foxtrot-recording-surgical-morbidity-after-surgery.md) → [after surgery](../concepts/trial-phase-after-surgery.md)
- placements: [Vital signs after surgery](../statements/foxtrot-vital-signs-after-surgery.md) → [after surgery](../concepts/trial-phase-after-surgery.md)
- placements: [12-week course: all 12 weeks post-op](../statements/foxtrot-12-weeks-post-operative-chemotherapy.md) → [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md)
- placements: [24-week course: all 24 weeks post-op](../statements/foxtrot-24-weeks-post-operative-chemotherapy.md) → [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md)
- placements: [Quality of life forms before 1st post-op chemotherapy](../statements/foxtrot-completing-quality-of-life-forms-before-1st-post-op-chemotherapy.md) → [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md)
- placements: [Ongoing complications: the oncologist may start later](../statements/foxtrot-later-start-with-ongoing-surgical-complications.md) → [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md)
- placements: [Postoperative chemotherapy 4-8 weeks after surgery](../statements/foxtrot-start-postoperative-chemotherapy-4-to-8-weeks-after-surgery.md) → [post-operative treatment](../concepts/trial-phase-post-operative-treatment.md)
- placements: [Abdominal CT annually for the first 3 years](../statements/foxtrot-abdominal-ct-annually.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Annual follow-up 1 year post rand](../statements/foxtrot-annual-follow-up-1-year-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Annual follow-up 2+ years post rand](../statements/foxtrot-annual-follow-up-2-plus-years-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Blood test at clinical follow-up](../statements/foxtrot-blood-test-at-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CEA 1 year post rand](../statements/foxtrot-cea-assessment-1-year-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CEA 2 yrs post rand](../statements/foxtrot-cea-assessment-2-yrs-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CEA at clinical follow-up](../statements/foxtrot-cea-assessment-at-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CEA every 6 months](../statements/foxtrot-cea-every-6-months.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Clinical evaluations, physical examination 2 yrs post rand](../statements/foxtrot-clinical-evaluations-and-physical-examination-2-yrs-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Clinical, physical examination at clinical follow-up](../statements/foxtrot-clinical-evaluations-and-physical-examination-at-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Colonoscopy 2 yrs post rand](../statements/foxtrot-colonoscopy-2-yrs-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Quality of life forms 1 year post rand](../statements/foxtrot-completing-quality-of-life-forms-1-year-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Concomitant medication 2 yrs post rand](../statements/foxtrot-concomitant-medication-2-yrs-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Concomitant medication at clinical follow-up](../statements/foxtrot-concomitant-medication-at-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CT scan 2 yrs post rand](../statements/foxtrot-ct-scan-2-yrs-post-rand.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [CT scan at clinical follow-up](../statements/foxtrot-ct-scan-at-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Full investigation for recurrent disease at 2 years](../statements/foxtrot-full-investigation-at-2-years.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Investigations after 3 years: clinical discretion](../statements/foxtrot-investigations-after-3-years.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Regular clinical follow-up as per usual practice](../statements/foxtrot-regular-clinical-follow-up.md) → [follow-up](../concepts/trial-phase-follow-up.md)
- placements: [Arm A: 6 weeks pre-op, surgery, 18 (or 6) weeks post-op](../statements/foxtrot-arm-a-treatment-course.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Arm B: as Arm A, panitumumab for the first 6 weeks](../statements/foxtrot-arm-b-treatment-course.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Arm C: surgery, then 24 (or 12) weeks post-op](../statements/foxtrot-arm-c-treatment-course.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawn from follow-up: ask about registry data](../statements/foxtrot-ask-about-registry-data.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Assessment of causality must be made by a doctor.](../statements/foxtrot-causality-is-assessed-by-a-doctor.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [No local assessment: Chief Investigator assigns causality](../statements/foxtrot-chief-investigator-assigns-causality.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Disagreement: Chief Investigator may comment](../statements/foxtrot-chief-investigator-may-comment-on-the-assessment.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR: Chief Investigator may ask the clinical team](../statements/foxtrot-chief-investigator-may-request-information.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: Chief Investigator reviews every one](../statements/foxtrot-chief-investigator-reviews-all-saes.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Collect SAEs until 60 days after the last treatment](../statements/foxtrot-collect-saes-until-60-days-after-treatment.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: diagnosis, duration, action, outcome, causality](../statements/foxtrot-collect-the-information-on-each-sae.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawn from follow-up: confirm use of routine data](../statements/foxtrot-confirm-use-of-standard-follow-up-data.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Complete withdrawal: only earlier data can be used](../statements/foxtrot-data-use-after-complete-withdrawal.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawal: document the details in the notes](../statements/foxtrot-document-a-withdrawal-in-the-notes.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: fax the SAE Form to the BCTU within 24 hours](../statements/foxtrot-fax-the-sae-form-within-24-hours.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [All pregnancies are followed up for outcome.](../statements/foxtrot-follow-up-pregnancies-for-outcome.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE at the end of the study: follow up to the outcome](../statements/foxtrot-follow-up-saes-until-the-final-outcome.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawal: inform the Trial Office](../statements/foxtrot-inform-the-trial-office-of-a-withdrawal.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [No doctor: initial SAE report within 24 hours](../statements/foxtrot-initial-sae-report-without-a-doctor.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: the investigator assigns causality before reporting](../statements/foxtrot-investigator-assigns-causality-before-reporting.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [AE: the investigator judges seriousness and causality](../statements/foxtrot-investigator-judges-seriousness-and-causality.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Patient keeps the card with them at all times](../statements/foxtrot-keep-the-patient-card-at-all-times.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Disagreement on an SAE: local assessment stands](../statements/foxtrot-local-assessment-is-not-over-ruled.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Initial SAE report: medical assessment to follow](../statements/foxtrot-medical-assessment-after-an-initial-sae-report.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Monitor adverse events throughout the course of the study](../statements/foxtrot-monitor-adverse-events.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: no report by the site to MHRA or main REC](../statements/foxtrot-no-site-report-to-mhra-or-main-rec.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR compromising safety: BCTU notifies Investigators](../statements/foxtrot-notify-investigators-of-susars.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Ask participants to report any pregnancy](../statements/foxtrot-participants-report-pregnancies.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Patients may withdraw at any time](../statements/foxtrot-patients-may-withdraw-at-any-time.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawn from treatment: protocol follow-up continues](../statements/foxtrot-protocol-follow-up-after-withdrawal-from-treatment.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: provide follow-up information when available](../statements/foxtrot-provide-follow-up-information-on-saes.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Death: provide post-mortem findings to the BCTU](../statements/foxtrot-provide-post-mortem-findings.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [All SAEs must be recorded on the SAE Form.](../statements/foxtrot-record-saes-on-the-sae-form.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [New condition behind a procedure must be reported](../statements/foxtrot-report-a-new-condition-behind-a-procedure.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Pregnancy outcome that is an SAE: report on the CRF](../statements/foxtrot-report-pregnancy-outcomes-that-are-saes.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: report to local committees if required](../statements/foxtrot-report-saes-to-local-committees.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: report to the host institution](../statements/foxtrot-report-saes-to-the-host-institution.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR: BCTU reports within 7 days (fatal) or 15 days](../statements/foxtrot-report-susars-to-the-authorities.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR incomplete: BCTU asks the local investigator](../statements/foxtrot-request-follow-up-information-on-a-susar.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Death from disease progression: return an SAE form](../statements/foxtrot-sae-form-for-death-from-disease-progression.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR follow-up: BCTU sends it to MHRA and main REC](../statements/foxtrot-send-susar-follow-up-to-the-authorities.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Withdrawn from follow-up: standard practice](../statements/foxtrot-standard-follow-up-after-withdrawal-from-follow-up.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SAE: supplementary investigations as judged clinically](../statements/foxtrot-supplementary-investigations-of-saes.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [SUSAR: Chief Investigator reviews within 24 hours](../statements/foxtrot-urgent-review-of-susars.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Expected events: use the latest IB or SPC](../statements/foxtrot-use-the-current-product-information.md) → [throughout the study](../concepts/trial-phase-throughout.md)
- placements: [Reaction to another licensed drug: yellow card](../statements/foxtrot-yellow-card-for-other-licensed-drugs.md) → [throughout the study](../concepts/trial-phase-throughout.md)
