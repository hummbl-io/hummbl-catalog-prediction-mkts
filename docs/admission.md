# Admission Packet — hummbl-catalog-prediction-mkts

`repo_init_packet` fields per `hummbl-repo-factory/schemas/repo_init_packet.schema.json`:

| Field | Value |
|---|---|
| repo_name | hummbl-catalog-prediction-mkts |
| purpose | Catalog surface for the Prediction Markets aggregator pillar — curated index of the pillar's aggregator lanes, source families, and entity coverage |
| non_purpose | Not a live-state bus; not a secrets store; not remote-published |
| owner | Reuben Bowlby (hummbl-io) |
| visibility | private |
| phase | -1-admission |
| bootstrap_files | README.md, CONSTITUTION.md, AGENTS.md, hummbl.repo.yaml, LICENSE, .gitignore, docs/admission.md, docs/consolidation-plan.md, docs/catalog.md, _receipts/bootstrap.jsonl |
| first_gate | G-ADMISSION-PACKET-PRESENT |
| gates | G-ADMISSION-PACKET-PRESENT, G-AUTHORITY-DECLARED, G-CONSOLIDATION-PATH-DECLARED, G-BOOTSTRAP-RECEIPT |
| consolidation_target | hummbl-aggregators (proposed; pending proposal Q4) |
| retirement_trigger | No validated gate or active decision after 30 days |
| receipt_path | _receipts/bootstrap.jsonl |

## Predicate evidence

pillar has TIER_A aggregator density (registry/planes.yaml aggregator_domains evidence: TIER_A=63, 13 pillars with JSON catalog data).

## Registry row

`registry/repo-names.yaml` → `allocations.hummbl-catalog-prediction-mkts` (`status: admitted` at mint;
flipped to `active` on wave close).
