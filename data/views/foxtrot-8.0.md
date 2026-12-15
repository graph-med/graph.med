---
# Card #449's scratch view of FOxTROT v8.0 (spec §5.2 'The tree'): the trial population as scope root, its first
# axis the hierarchy over the population slot. The draft visit axis is proposed for it, not offered.
id: views/foxtrot-8.0
type: view
view_kind: selection
filter:
  sources:
  - sources/foxtrot-8.0
group_by:
- axes/foxtrot-population
anchor_slot: population
scope_root: concepts/patients-eligible-for-foxtrot
---

# views/foxtrot-8.0

view `views/foxtrot-8.0`

- filter.sources: [FOxTROT protocol 8.0](../sources/foxtrot-8.0.md)
- group_by: [Population](../axes/foxtrot-population.md)
- scope_root: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
