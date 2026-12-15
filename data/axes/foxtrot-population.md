---
# Card #449: the view's tree of patient groups, one arm group under the trial population.
id: axes/foxtrot-population
type: axis
lang: en
label: Population
short_label: Population
carrier: hierarchy
slot: population
several: false
rule: Each population a statement of the view names hangs under the population it is randomised from, by the in_scope_of edge
  the allocation gives, up to the patients eligible for FOxTROT, the view's scope root.
proposed_by: agent
views:
- view: views/foxtrot-8.0
  status: asserted
  since: '2026-12-15'
placements:
  concepts/foxtrot-arms-a-and-b: concepts/patients-eligible-for-foxtrot
---

# Population

axis `axes/foxtrot-population`

- views.view: [views/foxtrot-8.0](../views/foxtrot-8.0.md)
- placements: [patients allocated pre- plus post-operative chemotherapy (Arms A and B)](../concepts/foxtrot-arms-a-and-b.md) → [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
