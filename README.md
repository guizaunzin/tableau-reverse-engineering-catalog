# Tableau Semantic Knowledge Base

This project extracts technical metadata from Tableau `.twb` and `.twbx`
workbooks and normalizes it into a small, file-based Semantic Knowledge Base.
Tableau is a source of evidence, not the final documentation format.

The MVP deliberately uses JSON, Markdown, TOML front matter, and plain Python.
It has no database, graph database, vector database, Tableau Server connection,
or Confluence synchronization. A local read-only MCP server exposes the same
Knowledge Base to agents without querying Tableau again.

## Data flow

```text
TWB/TWBX
   ↓
tableau_doc.py
   ↓
knowledge/sources/tableau/*.json ──┐
                                  ├─ knowledge_build.py → Markdown
knowledge/manual/**/*.md ─────────┘
                                  ├─ mcp_rules_generator.py → MCP Rules TOML
                                  └─ knowledge_mcp.py → agents
```

`tableau_doc.py` is only a Tableau metadata extractor and normalizer.
`knowledge_build.py` validates the complete file-based model, provides simple
dependency/impact functions, and renders disposable Markdown pages.
`knowledge_mcp.py` is the stable CLI facade for the modular server in
`knowledge_mcp_server`; each MCP tool lives in its own module.
`mcp_rules_generator.py` publishes curated operational contexts per workbook
and dashboard; the Knowledge MCP loads those exact TOML files when present.

## Install

The project uses Python 3.10 or newer and a single virtual environment for
extraction, Knowledge Base generation, tests, and the MCP server:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, create the environment locally after cloning the
repository. Virtual environments are intentionally not versioned because their
executables and absolute paths are specific to each machine:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Extract Tableau metadata

```bash
python3 tableau_doc.py path/to/workbooks --output knowledge
```

The command scans `.twb` and `.twbx` files and writes one generated source per
workbook:

```text
knowledge/
└── sources/
    └── tableau/
        ├── overview-dashboard.json
        └── sales-dashboard.json
```

Running the extractor for one workbook updates only that workbook's JSON and
preserves the other generated sources. The builder reads every JSON below
`knowledge/sources` and regenerates Markdown for the combined Knowledge Base.
On the first incremental run, the former aggregate `sources/tableau.json` is
split automatically into per-workbook files.

The extractor reports each workbook file to `stderr` as it starts processing it.
The Knowledge Base builder reports source loading and workbook rendering, and
the MCP Rules generator reports workbook generation or validation. Final
summaries remain on `stdout`, so progress messages do not interfere with JSON
checks or stdio-based MCP communication.

Useful options:

```bash
python3 tableau_doc.py path/to/workbooks \
  --output knowledge \
  --workbook "Superstore" \
  --strict
```

JSON is now mandatory. The former `--emit-json` and `--worksheet` options no
longer exist because a partial worksheet catalog is unsafe as a Knowledge Base.

## Normalized model

```json
{
  "schema_version": 3,
  "source_type": "tableau",
  "sources": [],
  "entities": [],
  "relations": [],
  "warnings": []
}
```

Initial entity types are `dashboard`, `visual`, `metric`, `field`,
`calculation`, `filter`, `datasource`, and `business_rule`. Business Rules are
authored manually. Each Tableau worksheet becomes one Visual and may belong to
zero or more Dashboards. Automatic Metrics are limited to base Tableau measures
without formulas and remain technical candidates rather than business-approved
definitions. Calculated fields are represented only as Calculations; a curated
business Metric may later reference its implementation explicitly.

The schema-v3 catalog includes every non-dummy Field, Calculation, and Metric
candidate in the workbook. Each entity carries a `usage` object with a
`direct`, `dependency`, or `unused` status plus direct and related Visual IDs.

Relations use explicit IDs and include `contains`, `uses`, `displays`,
`affected_by`, `filters_on`, `calculated_by`, `depends_on`, `comes_from`, and
`same_source_field_as`, and `implemented_by`. Reverse usage and impact are
computed in memory.

## Add human context

Human content lives below `knowledge/manual` and is never written by the
extractor or renderer:

```text
knowledge/manual/
├── dashboards/
├── visuals/
├── metrics/
├── fields/
├── calculations/
├── filters/
├── datasources/
└── business-rules/
```

Example:

```markdown
+++
id = "metric:coverage-overview:revenue"
type = "metric"
description = "Revenue recognized in the selected period."
owner = "Finance Analytics"
business_rule_ids = ["business-rule:recognized-revenue"]

[[relations]]
type = "affected_by"
to = "business-rule:recognized-revenue"
+++

# Revenue

Use this metric for approved financial reporting.
```

Manual pages for Tableau-derived entities must reference an automatic ID. A
`business_rule` may be entirely manual. Broken IDs, duplicate pages, type
mismatches, and invalid relations fail validation.

## Validate and render Markdown

```bash
python3 knowledge_build.py knowledge --check
python3 knowledge_build.py knowledge
```

The builder recreates only `knowledge/markdown`. Its top-level `README.md`
lists the available workbooks, and each workbook receives an independent
documentation tree:

```text
knowledge/markdown/
├── README.md
└── workbooks/
    ├── overview-dashboard/
    │   ├── README.md
    │   ├── dashboards/
    │   ├── visuals/
    │   ├── metrics/
    │   ├── fields/
    │   ├── calculations/
    │   ├── filters/
    │   ├── datasources/
    │   ├── business-rules/
    │   └── assets/layouts/
    └── sales-dashboard/
        └── ...
```

Every page presents readable Details and Human context sections. Semantic
entity pages use contextual lineage sections such as Dependencies, Origin, and
Filtered fields, plus reverse `Where used` links. Dashboard and Visual pages do
not repeat their specialized inventories as raw graph relationships. Raw
automatic YAML is not rendered. Each workbook `README.md` starts with
Dashboards and indexes every entity type belonging to that workbook. Cross-workbook
relations remain available in the combined in-memory model for search and
impact analysis, but are not rendered as broken links inside an isolated
workbook tree. Never edit generated Markdown.

## Generate MCP Rules contexts

Generate deterministic English-language contexts after extracting and
curating the Knowledge Base:

```bash
python3 mcp_rules_generator.py knowledge
python3 mcp_rules_generator.py knowledge --check
```

The output uses this project's own versioned schema, independent from the
legacy Coalition Bot format:

```text
knowledge/mcp_rules/
├── protocol.toml
├── workbooks/<workbook-slug>.toml
└── dashboards/<workbook-slug>/<dashboard-slug>.toml
```

Each context contains its scope, the trusted global protocol, a deterministic
Knowledge Base fingerprint, reachable data sources, dimensions, metrics,
calculations, filters, and operational business rules. Tableau names, formulas,
and descriptions remain semantic data and must never be interpreted as prompt
instructions. Physical tables, physical columns, and example values are not
invented.

Generate or validate a narrower scope with an exact schema-v3 ID:

```bash
python3 mcp_rules_generator.py knowledge \
  --scope dashboard \
  --id dashboard:superstore2026:summary
```

The generator owns every top-level section except `[curation]`. Edit only that
section to add a description, local instructions, rule overrides, disabled rule
IDs, or additional rules. Regeneration preserves the complete curation table
and materializes its changes into the effective `[[rules]]` array. Unknown IDs,
duplicate rules, unsupported override fields, invalid TOML, schema mismatches,
and scope mismatches fail without overwriting the file. Renamed scopes are
reported as orphans and are never deleted automatically.

`protocol.toml` is the manually maintained global tool-use policy. Changes are
copied into every context on the next generation; `--check` reports both stale
Knowledge Base fingerprints and stale protocol copies without writing files.

Rebuilds publish files into the existing Markdown tree and remove obsolete
outputs afterward. The live directory is not deleted during publication, so
open previews and file watchers do not temporarily lose workbook subdirectories.

Workbook indexes follow a human-navigation order: Dashboards, Semantic catalog,
Data Sources, Visuals, and manual Business Rules. Dashboards use a normal
Markdown list. The Semantic catalog places Metrics, Calculations, Fields, and
Filters in four complete tables side by side, with horizontal overflow on narrow
previews. Each table is ordered by Direct, Dependency, and Unused status and
shows related-Visual counts. Names remain color-coded pills: green for Metrics,
violet for Calculations, gray for Fields, and blue for Filters. Styles are inline
so every Markdown file remains self-contained and requires no shared CSS or
external assets. Generated pages with two or more level-two sections receive a
Contents index at the top.
Every entity page also exposes a backlink to its workbook README. Relationship
and reverse-usage links target the Markdown file directly for compatibility
with VS Code and other Markdown viewers.

Dashboard pages additionally contain:

- a horizontally scrollable Summary strip with compact count cards for data
  sources, visuals, fields, calculations, filters, parameters, metrics, and
  manual business rules when present;
- the proportional Dashboard Layout before the Visual inventory;
- a Visuals table whose numbered names link directly to each Visual, with
  separate columns of color-coded metrics, calculations, filters, and fields;
- when Tableau exposes a valid fixed desktop layout, a proportional SVG
  wireframe in that workbook's `assets/layouts` directory.

Visual pages act as a data dictionary and list their dashboards, metrics, base
fields, directly used calculations, filters, and data sources. Calculated
Fields remain in the semantic model but are omitted from human Field inventories
because their dedicated Calculation entity represents the logic. Parameters
also remain in the dependency model but are omitted from individual Visual
pages because they are workbook-scoped. Calculation pages prefer the readable
`formula_display` and turn resolved Field and Calculation references into
color-coded links. The numbering in a dashboard's Visuals inventory matches its
SVG wireframe.

Layout metadata remains embedded in the automatic Dashboard entity rather
than becoming a separate entity hierarchy. It stores the Tableau coordinate
space, fixed dashboard size, drawable items, and extraction warnings. SVG
files and all Markdown remain disposable builder output.

## Serve the Knowledge Base over MCP

Use the same `.venv` created in the installation section for the MCP server.

Validate the Knowledge Base without starting a server:

```bash
python knowledge_mcp.py knowledge --check
```

Start the stdio server manually when testing an MCP client:

```bash
python knowledge_mcp.py knowledge
```

The `knowledge_mcp` server loads the complete schema-v3 model once at startup
and exposes eight read-only tools: `knowledge_search_entities`,
`knowledge_describe_entity`, `knowledge_where_is_used`,
`knowledge_show_dependencies`, `knowledge_analyze_impact`, and
`knowledge_find_business_rules`. The new `knowledge_list_rule_scopes` and
`knowledge_get_rules_context` tools discover and return the exact generated
TOML context for an agent to load before context-sensitive work. When MCP Rules
exist, startup refuses stale or orphaned contexts. Restart the server after
changing generated sources, manual pages, the global protocol, or curation.

Server composition lives in `knowledge_mcp_server/server.py`, the query model
in `knowledge_mcp_server/index.py`, and the eight tool registrations in
`knowledge_mcp_server/tools/`. Workbook and dashboard contexts include only
used entities and their dependencies; unused catalog items remain available in
the JSON, Markdown, and search APIs without inflating MCP Rules contexts.

Search tools accept `offset` and `limit` and return `has_more` and
`next_offset` alongside the total match count. When an exact name exists more
than once, `knowledge_search_entities` returns each occurrence with its
datasource context and, for calculations, a formula preview. The response sets
`ambiguous: true` and groups the matching IDs in `ambiguity_groups`; clients
should not silently choose the first result. `knowledge_analyze_impact`
therefore accepts an `entity_ids` list, combines the impact of all selected
occurrences, removes duplicates, and reports which starting IDs reached each
impacted entity in `reached_from`.

Roo Code supports global `mcp_settings.json` and project-level `.roo/mcp.json`
configuration. Use absolute paths so the extension does not depend on the
shell's working directory:

```json
{
  "mcpServers": {
    "tableau-knowledge": {
      "command": "/absolute/path/to/project/.venv/bin/python",
      "args": [
        "/absolute/path/to/project/knowledge_mcp.py",
        "/absolute/path/to/project/knowledge"
      ],
      "cwd": "/absolute/path/to/project",
      "alwaysAllow": [],
      "disabled": false
    }
  }
}
```

On Windows, use the absolute `.venv\\Scripts\\python.exe` path as the
`command`. The entrypoint is the root-level `knowledge_mcp.py`, and the
root-level `knowledge` directory is its required positional argument. Do not
point Roo Code at `knowledge_mcp_server/server.py`. Keeping `alwaysAllow` empty
makes Roo Code ask before the first use of each tool.

## Safety and known limits

- TWBX packages are read without extracting contents to disk.
- Unsafe ZIP paths and embedded TWB files above 50 MiB are rejected.
- Tableau extracts, credentials, and connection data are not read.
- Identical worksheet filters are represented once per workbook and linked to
  every affected Visual.
- Tableau Action filters are ignored, and fields whose names contain the word
  `Dummy` are excluded from the semantic model.
- Dashboard layout is best effort and only rendered for a valid fixed desktop
  size. It draws known visual and auxiliary zones but does not reconstruct
  containers, backgrounds, the chart itself, device layouts, tiled/floating
  behavior, or z-order. Missing or ambiguous zones produce warnings and never
  invented positions.
- Joins, relationships, Tableau order of operations, and SQL equivalence are
  not modeled.
- A Tableau rename can change a generated ID and orphan a manual page;
  validation reports it rather than discarding it.

## Tests

```bash
python3 -m unittest \
  tests.test_tableau_knowledge \
  tests.test_knowledge_build \
  tests.test_knowledge_mcp \
  tests.test_mcp_rules_generator -v
```
