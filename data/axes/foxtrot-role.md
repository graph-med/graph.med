---
# The roles the FOxTROT protocol names as acting, as a statement dimension (spec §5.2 "The tree", §4.1), proposed by
# card #458 and asserted for the view by it.
id: axes/foxtrot-role
type: axis
lang: en
label: Role
short_label: Role
carrier: dimension
slot: role
values:
- concepts/trial-role-oncologist
- concepts/trial-role-research-nurse
- concepts/trial-role-research-staff
- concepts/trial-role-medically-qualified-doctor
- concepts/trial-role-surgical-team
- concepts/trial-role-gi-radiologist
- concepts/trial-role-lead-radiologist
- concepts/trial-role-gi-histopathologist
- concepts/trial-role-pharmacist
- concepts/trial-role-local-investigator
- concepts/trial-role-chief-investigator
- concepts/trial-role-study-office
question: Who acts?
rule: The value is the role the place names as the one who does the action, decides on it or answers for it, never a person.
  Where two printings of one action name two roles, the value is the one of the sentence that instructs it, with a rationale.
  A place that names several roles as alternatives, or none, gives no value, which means not distinguished and never everyone.
proposed_by: maintainer
views:
- view: views/foxtrot-8.0
  status: asserted
  since: '2026-12-23'
placements:
  statements/foxtrot-later-start-with-ongoing-surgical-complications: concepts/trial-role-oncologist
  statements/foxtrot-consent-for-ras-testing-at-the-first-visit:
    place: concepts/trial-role-research-nurse
    rationale: '"The Nurse Specialist or Research Nurse … obtaining consent and transferring tissue for the RAS test" (p.
      11).'
  statements/foxtrot-nurse-coordinates-consent-for-the-study: concepts/trial-role-research-nurse
  statements/foxtrot-nurse-coordinates-transition-to-surgery: concepts/trial-role-research-nurse
  statements/foxtrot-nurse-coordinates-trial-information: concepts/trial-role-research-nurse
  statements/foxtrot-transfer-tissue-for-the-ras-test:
    place: concepts/trial-role-research-nurse
    rationale: '"The Nurse Specialist or Research Nurse … transferring tissue for the RAS test" (p. 11).'
  statements/foxtrot-participants-report-pregnancies:
    place: concepts/trial-role-research-staff
    rationale: '"inform members of their research team at site" (p. 18): the team that asks and is told.'
  statements/foxtrot-record-trial-data-on-crfs: concepts/trial-role-research-staff
  statements/foxtrot-submit-trial-data-to-the-study-office: concepts/trial-role-research-staff
  statements/foxtrot-causality-is-assessed-by-a-doctor: concepts/trial-role-medically-qualified-doctor
  statements/foxtrot-delegate-the-consent-process: concepts/trial-role-medically-qualified-doctor
  statements/foxtrot-eligibility-confirmed-by-a-doctor: concepts/trial-role-medically-qualified-doctor
  statements/foxtrot-elective-resection-by-a-colorectal-specialist: concepts/trial-role-surgical-team
  statements/foxtrot-fill-out-operative-and-discharge-proforma: concepts/trial-role-surgical-team
  statements/foxtrot-central-training-of-the-site-gi-radiologist: concepts/trial-role-gi-radiologist
  statements/foxtrot-central-review-of-ct-scans: concepts/trial-role-lead-radiologist
  statements/foxtrot-training-of-the-gi-histopathologist: concepts/trial-role-gi-histopathologist
  statements/foxtrot-pharmacist-checks-the-panitumumab: concepts/trial-role-pharmacist
  statements/foxtrot-pharmacist-faxes-the-proof-of-receipt: concepts/trial-role-pharmacist
  statements/foxtrot-pharmacist-fills-in-the-proof-of-receipt: concepts/trial-role-pharmacist
  statements/foxtrot-fax-the-sae-form-within-24-hours:
    place: concepts/trial-role-local-investigator
    rationale: '"To fax SAE forms to BCTU within 24 hours of becoming aware" is listed under "Local Principal Investigator"
      (p. 21); p. 20 names the research staff only as those who become aware.'
  statements/foxtrot-investigator-assigns-causality-before-reporting: concepts/trial-role-local-investigator
  statements/foxtrot-investigator-judges-seriousness-and-causality: concepts/trial-role-local-investigator
  statements/foxtrot-no-site-report-to-mhra-or-main-rec: concepts/trial-role-local-investigator
  statements/foxtrot-provide-follow-up-information-on-saes: concepts/trial-role-local-investigator
  statements/foxtrot-report-saes-to-local-committees: concepts/trial-role-local-investigator
  statements/foxtrot-report-saes-to-the-host-institution: concepts/trial-role-local-investigator
  statements/foxtrot-sign-the-investigators-agreement: concepts/trial-role-local-investigator
  statements/foxtrot-supplementary-investigations-of-saes: concepts/trial-role-local-investigator
  statements/foxtrot-yellow-card-for-other-licensed-drugs: concepts/trial-role-local-investigator
  statements/foxtrot-chief-investigator-assigns-causality: concepts/trial-role-chief-investigator
  statements/foxtrot-chief-investigator-may-comment-on-the-assessment: concepts/trial-role-chief-investigator
  statements/foxtrot-chief-investigator-may-request-information: concepts/trial-role-chief-investigator
  statements/foxtrot-chief-investigator-reviews-all-saes: concepts/trial-role-chief-investigator
  statements/foxtrot-local-assessment-is-not-over-ruled: concepts/trial-role-chief-investigator
  statements/foxtrot-urgent-review-of-susars: concepts/trial-role-chief-investigator
  statements/foxtrot-notify-investigators-of-susars: concepts/trial-role-study-office
  statements/foxtrot-report-susars-to-the-authorities: concepts/trial-role-study-office
  statements/foxtrot-request-follow-up-information-on-a-susar: concepts/trial-role-study-office
  statements/foxtrot-send-susar-follow-up-to-the-authorities: concepts/trial-role-study-office
  statements/foxtrot-study-office-informs-of-the-panitumumab-allocation: concepts/trial-role-study-office
---

# Role

axis `axes/foxtrot-role`

- values: [oncologist](../concepts/trial-role-oncologist.md), [nurse specialist or research nurse](../concepts/trial-role-research-nurse.md), [research staff at the site](../concepts/trial-role-research-staff.md), [medically qualified doctor](../concepts/trial-role-medically-qualified-doctor.md), [surgical team](../concepts/trial-role-surgical-team.md), [site GI radiologist](../concepts/trial-role-gi-radiologist.md), [FOxTROT lead radiologist](../concepts/trial-role-lead-radiologist.md), [GI histopathologist](../concepts/trial-role-gi-histopathologist.md), [pharmacist](../concepts/trial-role-pharmacist.md), [local investigator](../concepts/trial-role-local-investigator.md), [Chief Investigator](../concepts/trial-role-chief-investigator.md), [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
- views.view: [views/foxtrot-8.0](../views/foxtrot-8.0.md)
- placements: [Ongoing complications: the oncologist may start later](../statements/foxtrot-later-start-with-ongoing-surgical-complications.md) → [oncologist](../concepts/trial-role-oncologist.md)
- placements: [Consent for RAS testing at the first visit](../statements/foxtrot-consent-for-ras-testing-at-the-first-visit.md), [Transfer the biopsy tissue for the RAS test](../statements/foxtrot-transfer-tissue-for-the-ras-test.md), [Ask participants to report any pregnancy](../statements/foxtrot-participants-report-pregnancies.md), [SAE: fax the SAE Form to the BCTU within 24 hours](../statements/foxtrot-fax-the-sae-form-within-24-hours.md)
- placements.place: [nurse specialist or research nurse](../concepts/trial-role-research-nurse.md), [research staff at the site](../concepts/trial-role-research-staff.md), [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [Research nurse: part in consent for the main study](../statements/foxtrot-nurse-coordinates-consent-for-the-study.md) → [nurse specialist or research nurse](../concepts/trial-role-research-nurse.md)
- placements: [Research nurse: transition from chemotherapy to surgery](../statements/foxtrot-nurse-coordinates-transition-to-surgery.md) → [nurse specialist or research nurse](../concepts/trial-role-research-nurse.md)
- placements: [Research nurse: coordinate the trial information](../statements/foxtrot-nurse-coordinates-trial-information.md) → [nurse specialist or research nurse](../concepts/trial-role-research-nurse.md)
- placements: [Record trial data on Case Report Forms (CRFs)](../statements/foxtrot-record-trial-data-on-crfs.md) → [research staff at the site](../concepts/trial-role-research-staff.md)
- placements: [Submit trial data to the FOxTROT Study office](../statements/foxtrot-submit-trial-data-to-the-study-office.md) → [research staff at the site](../concepts/trial-role-research-staff.md)
- placements: [Assessment of causality must be made by a doctor.](../statements/foxtrot-causality-is-assessed-by-a-doctor.md) → [medically qualified doctor](../concepts/trial-role-medically-qualified-doctor.md)
- placements: [Consent process may be delegated to another doctor](../statements/foxtrot-delegate-the-consent-process.md) → [medically qualified doctor](../concepts/trial-role-medically-qualified-doctor.md)
- placements: [Eligibility confirmed by a medically qualified doctor](../statements/foxtrot-eligibility-confirmed-by-a-doctor.md) → [medically qualified doctor](../concepts/trial-role-medically-qualified-doctor.md)
- placements: [Elective resection by a colorectal specialist](../statements/foxtrot-elective-resection-by-a-colorectal-specialist.md) → [surgical team](../concepts/trial-role-surgical-team.md)
- placements: [Surgical team: operative and discharge proforma](../statements/foxtrot-fill-out-operative-and-discharge-proforma.md) → [surgical team](../concepts/trial-role-surgical-team.md)
- placements: [Site GI radiologist: central radiological training](../statements/foxtrot-central-training-of-the-site-gi-radiologist.md) → [site GI radiologist](../concepts/trial-role-gi-radiologist.md)
- placements: [Central review of the baseline and interval CT scans](../statements/foxtrot-central-review-of-ct-scans.md) → [FOxTROT lead radiologist](../concepts/trial-role-lead-radiologist.md)
- placements: [GI histopathologist: trial-specific training days](../statements/foxtrot-training-of-the-gi-histopathologist.md) → [GI histopathologist](../concepts/trial-role-gi-histopathologist.md)
- placements: [Pharmacist: check the panitumumab supplied](../statements/foxtrot-pharmacist-checks-the-panitumumab.md) → [pharmacist](../concepts/trial-role-pharmacist.md)
- placements: [The pharmacist faxes the Proof of Receipt form to Amgen.](../statements/foxtrot-pharmacist-faxes-the-proof-of-receipt.md) → [pharmacist](../concepts/trial-role-pharmacist.md)
- placements: [The pharmacist enters the data into the Proof of Receipt form.](../statements/foxtrot-pharmacist-fills-in-the-proof-of-receipt.md) → [pharmacist](../concepts/trial-role-pharmacist.md)
- placements: [SAE: the investigator assigns causality before reporting](../statements/foxtrot-investigator-assigns-causality-before-reporting.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [AE: the investigator judges seriousness and causality](../statements/foxtrot-investigator-judges-seriousness-and-causality.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [SAE: no report by the site to MHRA or main REC](../statements/foxtrot-no-site-report-to-mhra-or-main-rec.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [SAE: provide follow-up information when available](../statements/foxtrot-provide-follow-up-information-on-saes.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [SAE: report to local committees if required](../statements/foxtrot-report-saes-to-local-committees.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [SAE: report to the host institution](../statements/foxtrot-report-saes-to-the-host-institution.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [Investigator signs the Investigator’s Agreement](../statements/foxtrot-sign-the-investigators-agreement.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [SAE: supplementary investigations as judged clinically](../statements/foxtrot-supplementary-investigations-of-saes.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [Reaction to another licensed drug: yellow card](../statements/foxtrot-yellow-card-for-other-licensed-drugs.md) → [local investigator](../concepts/trial-role-local-investigator.md)
- placements: [No local assessment: Chief Investigator assigns causality](../statements/foxtrot-chief-investigator-assigns-causality.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [Disagreement: Chief Investigator may comment](../statements/foxtrot-chief-investigator-may-comment-on-the-assessment.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [SUSAR: Chief Investigator may ask the clinical team](../statements/foxtrot-chief-investigator-may-request-information.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [SAE: Chief Investigator reviews every one](../statements/foxtrot-chief-investigator-reviews-all-saes.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [Disagreement on an SAE: local assessment stands](../statements/foxtrot-local-assessment-is-not-over-ruled.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [SUSAR: Chief Investigator reviews within 24 hours](../statements/foxtrot-urgent-review-of-susars.md) → [Chief Investigator](../concepts/trial-role-chief-investigator.md)
- placements: [SUSAR compromising safety: BCTU notifies Investigators](../statements/foxtrot-notify-investigators-of-susars.md) → [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
- placements: [SUSAR: BCTU reports within 7 days (fatal) or 15 days](../statements/foxtrot-report-susars-to-the-authorities.md) → [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
- placements: [SUSAR incomplete: BCTU asks the local investigator](../statements/foxtrot-request-follow-up-information-on-a-susar.md) → [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
- placements: [SUSAR follow-up: BCTU sends it to MHRA and main REC](../statements/foxtrot-send-susar-follow-up-to-the-authorities.md) → [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
- placements: [Study Office informs of the panitumumab allocation](../statements/foxtrot-study-office-informs-of-the-panitumumab-allocation.md) → [FOxTROT Study Office (BCTU)](../concepts/trial-role-study-office.md)
