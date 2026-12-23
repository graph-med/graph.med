---
# The view of the FOxTROT protocol 8.0 (cards #454, #458). Its scope tree ends in the trial population, whose arms
# the in_scope_of edges hang there; the first axis draws it, then the switch offers the chapters, the visits and
# phases, and the roles.
id: views/foxtrot-8.0
type: view
view_kind: selection
filter:
  sources:
  - sources/foxtrot-8.0
group_by:
- axes/foxtrot-population
- axes/foxtrot-visit
- axes/foxtrot-role
anchor_slot: population
scope_root: concepts/patients-eligible-for-foxtrot
path_by: axes/foxtrot-visit
---

# views/foxtrot-8.0

view `views/foxtrot-8.0`

- filter.sources: [FOxTROT protocol 8.0](../sources/foxtrot-8.0.md)
- group_by: [Population](../axes/foxtrot-population.md), [Visit](../axes/foxtrot-visit.md), [Role](../axes/foxtrot-role.md)
- scope_root: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- path_by: [Visit](../axes/foxtrot-visit.md)
