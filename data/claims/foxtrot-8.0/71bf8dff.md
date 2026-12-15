---
# The top of the trial's eligibility rule (spec §5.2 'Eligibility'): the inclusion list and the exclusion list joined
# by all_of, the connective their headings as printed. The concept of the trial population reaches it by defined_by.
id: claims/foxtrot-8.0/71bf8dff
type: claim
order: 1
lang: en
kind: criterion
section: '3'
label: 'Eligibility Criteria: Inclusion Criteria … Exclusion criteria'
combination:
  operator: all_of
  of:
  - claims/foxtrot-8.0/dd50f2ee
  - claims/foxtrot-8.0/7da835d0
  connective: Inclusion Criteria … Exclusion criteria
  source:
  - at: sources/foxtrot-8.0#page=12
    quote: Eligibility Criteria Inclusion Criteria
  - at: sources/foxtrot-8.0#page=12
    quote: Exclusion criteria 
  rationale: 'The page prints the inclusion list and then the exclusion list under one heading, "Eligibility Criteria": a
    patient is eligible where the inclusion list holds and none of the exclusion list does.'
source:
  at: sources/foxtrot-8.0#page=12
  quote: Eligibility Criteria Inclusion Criteria
---

# Eligibility Criteria: Inclusion Criteria … Exclusion criteria

claim `claims/foxtrot-8.0/71bf8dff`

- combination.of: [Inclusion Criteria](dd50f2ee.md), [Exclusion criteria](7da835d0.md)
- combination.source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
- source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
