# ELORA MEDAI Endometriosis Database

This add-on creates three new tables without dropping or altering existing ELORA tables.

## `endometriosis_sources`

| Field | Purpose |
|---|---|
| `id` | Primary key |
| `source_key` | Stable unique key for idempotent seeding |
| `title`, `authors`, `publisher` | Bibliographic metadata |
| `published_on`, `source_type`, `doi`, `url` | Date and traceable source identifiers |
| `origin` | Official web source or user-uploaded document |
| `verification_status` | Official guideline, secondary review, historical, or unverified |
| `notes` | Scope and limitations |

## `endometriosis_knowledge`

| Field | Purpose |
|---|---|
| `id`, `slug` | Primary key and stable knowledge key |
| `category`, `title` | Topic grouping |
| `summary_en`, `detail_en` | Evidence summaries in English |
| `summary_am` | Optional Amharic summary (currently empty pending clinical translation review) |
| `source_id` | Foreign key to the source register |
| `review_status`, `translation_status` | Editorial and clinical review workflow |
| `updated_at` | Record update timestamp |

## `endometriosis_medication_classes`

| Field | Purpose |
|---|---|
| `id`, `class_name` | Primary key and unique drug class |
| `examples` | Broad class examples; no dose schedules |
| `purpose_summary` | Source-linked high-level description |
| `safety_note` | Mandatory clinician review boundary |
| `source_id` | Foreign key to the source register |
| `review_status` | Marks class-level references as requiring clinician review |

## Deliberate exclusions

- No patient, symptom log, diagnosis, fertility, or identifiable health data is stored.
- No dose, prescription, patient-specific suitability, or treatment algorithm is stored.
- The uploaded medication summary is retained only as an unverified source record and is not imported into user-facing medication entries.
- The 2016 FIGO slide deck is tagged as historical, not current clinical guidance.
