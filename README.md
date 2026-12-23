# mkdocs-llmstxt-md

MkDocs plugin for LLM-friendly documentation that provides:

1. **Direct markdown serving** - Access original markdown at `page.md` URLs
2. **llms.txt generation** - Concise index file for LLM context
3. **llms-full.txt generation** - Complete documentation in single file
4. **Copy-to-markdown button** - Easy copying of source markdown

## Features

- 🚀 **Source-first approach** - Works with original markdown, no HTML parsing
- 🤖 **LLM optimized** - Token-efficient formats for AI consumption
- 📋 **Copy button** - One-click markdown copying for developers
- 🔗 **Dual URLs** - Both human-readable HTML and LLM-friendly markdown

This plugin is inspired by `mkdocs-llmstxt`, the key difference is that `mkdocs-llmstxt` take the parsing HTML approach which can be used with injected HTML. This plugin focus on the raw markdown approach, which makes things simpler if you only need to work with markdown content.
## Installation

```bash
uv pip install mkdocs-llmstxt-md
# or with pip
pip install mkdocs-llmstxt-md
```


## Usage

Add to your `mkdocs.yml`. At its simplest, no configuration is needed — sections are derived from your `nav`:

```yaml
plugins:
  - llmstxt-md
```

To customize titles, descriptions, or grouping for specific pages, add `sections` — once you provide any `sections`, only the pages you list are included and `nav` is no longer consulted:

```yaml
plugins:
  - llmstxt-md:
      sections:
        "Getting Started":
          - index.md: "Introduction to the project"
          - quickstart.md
```

## Configuration

- `sections`: Optional dict of section names to file patterns. Leave it empty/omitted to automatically mirror your `nav` structure (a nav `Section` becomes a heading; a top-level page not inside any section becomes its own heading, named after the page). Provide it to take full manual control over titles/grouping/descriptions — when non-empty, only the pages you list are included and `nav` is ignored.
- `preserve_markdown` keeps selected Markdown files at their original paths. The default is `[]`.
- `enable_markdown_urls`: Enable .md URL serving (default: true)
- `enable_llms_txt`: Generate llms.txt (default: true)
- `enable_llms_full`: Generate llms-full.txt (default: true)
- `enable_copy_button`: Add copy button to pages (default: true)

### Publish a Markdown download

For a file that needs its original name and frontmatter, such as an Agent Skill, list its path relative to `docs_dir`.

```yaml
plugins:
  - llmstxt-md:
      preserve_markdown:
        - SKILL.md
        - "skills/*/SKILL.md"
```

A link like `[Download](skills/report/SKILL.md)` in `docs/index.md` now points to the unchanged file at `site/skills/report/SKILL.md`. MkDocs copies it as a static file, so it gets no HTML page or copy button. Patterns are case-sensitive and `*` can span directories.

By default `llms.txt` lists these downloads under **Markdown files**. With explicit `sections`, add the paths to the sections where their links belong. `llms-full.txt` contains only rendered pages.

## Developer Setup

### Prerequisites

- Python 3.8+
- uv (recommended) or pip

### Installation for Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd mkdocs-llmstxt-md
   ```

2. Install in development mode:
   ```bash
   uv pip install -e .
   # or with pip
   pip install -e .
   ```

3. Verify installation:
   ```bash
   uv pip list | grep mkdocs-llmstxt-md
   # or with pip
   pip list | grep mkdocs-llmstxt-md
   ```

### Testing with the Test Site

The project includes a complete test site in `test-site/` to validate all plugin features:

1. **Build the test site:**
   ```bash
   cd test-site
   mkdocs build
   ```

2. **Serve the test site locally:**
   ```bash
   mkdocs serve
   ```
   Visit http://localhost:8000 to see the documentation

3. **Validate generated files:**
   After building, check the `test-site/site/` directory for:
   - `llms.txt` - Index file with markdown URLs
   - `llms-full.txt` - Complete documentation
   - `*.md` files alongside HTML pages (e.g., `index.md`, `quickstart/index.md`)
   - Copy button on each page (top-right corner)

4. **Test markdown URL access:**
   - Visit http://localhost:8000/index.md to see raw markdown
   - Visit http://localhost:8000/quickstart/index.md for quickstart markdown
   - Compare with HTML versions at http://localhost:8000/ and http://localhost:8000/quickstart/

### Test Site Structure

The test site demonstrates all plugin features:

```
test-site/
├── mkdocs.yml          # Plugin configuration example
└── docs/
    ├── index.md        # Homepage with tables and code
    ├── quickstart.md   # Getting started guide
    ├── installation.md # Detailed setup instructions
    ├── api/
    │   ├── overview.md # API documentation
    │   └── functions.md# Function reference
    └── advanced/
        └── configuration.md # Advanced config examples
```

### Running Tests

Run `python -m unittest discover -s tests` from the repository root with the plugin installed. The tests build temporary sites and check the generated files.

### Making Changes

1. Modify code in `src/mkdocs_llmstxt_md/`
2. Test changes: `cd test-site && mkdocs build`
3. Validate all features work as expected
4. Check generated files in `test-site/site/`
