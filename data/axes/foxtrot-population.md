---
# The arms of the FOxTROT protocol as the view's tree of patient groups (spec §5.2 "The tree", §4.1 "4. Shown"), a
# hierarchy over its anchor slot, proposed and asserted by card #458.
id: axes/foxtrot-population
type: axis
lang: en
label: Population and arms
short_label: Population
carrier: hierarchy
slot: population
several: false
rule: 'Each concept that is a statement''s population in the view, and each group above one, hangs under the population
  the protocol randomises it from: the two groups of the first randomisation under the trial population, the patients of
  the panitumumab randomisation and Arm A under the group allocated pre-operative chemotherapy, Arm B under the panitumumab
  randomisation. Every place is an in_scope_of edge of the pool; the root, the trial population, has none.'
proposed_by: maintainer
views:
- view: views/foxtrot-8.0
  status: asserted
  since: '2026-12-23'
placements:
  concepts/foxtrot-patients-in-arms-a-and-b: concepts/patients-eligible-for-foxtrot
  concepts/foxtrot-patients-in-arm-c: concepts/patients-eligible-for-foxtrot
  concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation: concepts/foxtrot-patients-in-arms-a-and-b
  concepts/foxtrot-patients-in-arm-a: concepts/foxtrot-patients-in-arms-a-and-b
  concepts/foxtrot-patients-in-arm-b: concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation
---

# Population and arms

axis `axes/foxtrot-population`

- views.view: [views/foxtrot-8.0](../views/foxtrot-8.0.md)
- placements: [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md) → [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- placements: [Arm C: surgery, then post-operative chemotherapy](../concepts/foxtrot-patients-in-arm-c.md) → [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- placements: [patients eligible for the FOxTROT panitumumab randomisation](../concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation.md) → [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- placements: [Arm A: pre- plus post-operative, no panitumumab](../concepts/foxtrot-patients-in-arm-a.md) → [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- placements: [Arm B: pre- plus post-operative, with panitumumab](../concepts/foxtrot-patients-in-arm-b.md) → [patients eligible for the FOxTROT panitumumab randomisation](../concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation.md)
