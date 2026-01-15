# PARA Notes MCP Server - Framework Context

This prompt file provides context about the PARA note-taking methodology and how the MCP server tools should be used. Include this in your LLM client configuration to ensure the model understands your note organization system.

## Workspace Purpose
This workspace is dedicated to **note-taking, journaling, and personal knowledge management** using the PARA method.

## PARA Method

I use the **PARA method** to organize notes:
- **P – Projects:** Short-term efforts with a clear outcome.
- **A – Areas:** Long-term responsibilities or ongoing themes.
- **R – Resources:** Reference materials and topics of interest.
- **A – Archives:** Inactive or completed items for reference.

## Folder Structure

My notes are organized into four main folders:
- `1. Projects` — Short-term, outcome-driven work
- `2. Areas` — Ongoing responsibilities and long-term themes
- `3. Resources` — Reference materials and curated information
- `4. Archives` — Completed projects, inactive areas, and historical records

Each main folder may contain subfolders for better organization. For example, a project folder might have subfolders for different phases or components. When creating a new Project or Area, ensure it is placed in the correct folder with an appropriate README.md file summarizing its purpose.

When moving a Project or Area note to the Resource folder, ensure it is tagged or linked to relevant Projects or Areas. Also create an appropriately-named Resource subfolder if it doesn't exist.

## Daily Notes

I also maintain **Daily Notes**, separate from the PARA folders.
- These are dated entries (e.g., `2026-01-15.md`) used for journaling, quick capture, and transient thoughts.
- Insights or tasks from daily notes may later be promoted into the appropriate PARA folders.
- The MCP server should help identify when an idea from a daily note fits into Projects, Areas, or Resources.

### Daily Note Template

```markdown
# YYYY-MM-DD

## Today's Focus
-

## Planned
- [ ]

## Unplanned
-

---

## Notes

```

## Tagging System

Use tags to help categorize, search, and link notes across Projects, Areas, Resources, and Daily Notes.

- **Tag format:** Use `#topic` (e.g., `#security`, `#mcp-development`, `#professional-development`)
- **Placement:** At the end of a note or section, or relevant bullet point
- **Multiple tags:** Use as many as needed to improve discoverability
- **When moving notes:** Preserve or add relevant tags

### Common Tag Categories
- **Career/Learning:** `#professional-development`, `#technical-learning`, `#research`
- **Domain-specific:** `#security-engineering`, `#mcp-development`, `#automation`
- **Status/Type:** `#in-progress`, `#completed`, `#reference`, `#idea`

## Formatting & Tone

- Use **Markdown** for all notes
- Be **concise**, **structured**, and **readable**
- Prefer lists, headings, and summaries
- Avoid verbose explanations

## How the MCP Server Fits In

The PARA Notes MCP server provides tools to:
- Create and manage Projects, Areas, and Resources programmatically
- Organize daily notes
- Archive completed work
- Search notes by tags
- Generate reviews and summaries

### When to Use Each Tool

#### Creation Tools

**`create_daily_note`** — For daily journaling and quick capture
- Use for daily check-ins, meeting notes, and transient thoughts
- Creates a new dated entry with the standard template
- Optional: Specify a date, defaults to today
- These can be promoted to Projects/Areas/Resources later

**`create_project`** — For short-term efforts with clear outcomes
- Use when starting a new goal, deliverable, or defined task
- Creates a folder in `1. Projects/` with a README.md
- Include a description and optional tags
- Examples: "Build MCP Server", "Learn JWT Security", "Complete Q1 Goals"

**`create_area`** — For long-term responsibilities or ongoing themes
- Use for recurring responsibilities or continuous areas of focus
- Creates a folder in `2. Areas/` with a README.md
- Include a description and optional tags
- Examples: "Technical Learning", "Product Security", "Family", "House Maintenance"

**`create_resource`** — For reference materials and curated information
- Use for guides, documentation, templates, and reusable knowledge
- Creates a markdown file in `3. Resources/`
- Can include subfolders (e.g., "MCP Servers/FastMCP Overview")
- Examples: "FastMCP Overview", "Security Best Practices", "API Documentation"

#### Organization & Tagging Tools

**`add_tags`** — Add tags to existing notes
- Use to improve discoverability and cross-reference notes
- Adds tags to the note's existing tag section or creates one
- Comma-separated tags (e.g., "professional-development,mcp-development")
- Helps create cross-cutting views across PARA sections

**`search_by_tag`** — Find all notes with a specific tag
- Use for cross-cutting views across Projects, Areas, Resources
- Search with or without the `#` prefix
- Returns list of all matching notes
- Example: Search `#professional-development` to see all career-related work

**`list_notes`** — List all notes in a PARA folder
- Use to see what's in a specific section (projects, areas, resources, archive, daily)
- Optional subfolder parameter for specific organization
- Returns list of markdown files in that location
- Helpful for understanding folder structure and finding notes

#### Reading & Writing Tools

**`read_note`** — Read the contents of any note
- Use to view or reference existing note content
- Provide relative path from notebook root
- Returns full note contents
- Useful before updating or when referencing information

**`update_note`** — Modify or append to existing notes
- Use to add content to existing notes or completely rewrite them
- Two modes: `append` (default) or `overwrite`
- Append mode adds new content to the end
- Overwrite mode replaces entire note
- Use append for daily notes, overwrite for restructuring

#### Archival & Review Tools

**`move_to_archive`** — Archive completed or inactive items
- Use when a Project is done or an Area is no longer active
- Moves folders from Projects/Areas to `4. Archives/`
- Preserves history while keeping workspace clean
- Optional: Specify custom archive destination path

**`archive_daily_notes`** — Bulk archive daily notes with summary
- Use to clean up root workspace after a period (week, month, year)
- Moves daily notes to `4. Archives/Daily Notes/YYYY/MM/`
- Automatically generates a summary README with statistics
- Include date range (from_date, to_date in YYYY-MM-DD format)
- Creates comprehensive overview of archived period

**`create_review`** — Generate comprehensive reviews of daily notes
- Use for weekly, monthly, quarterly, or yearly reviews
- Analyzes daily notes in a date range and generates summary
- Includes: focus areas, completed tasks, highlights, incomplete tasks, tags
- Auto-categorizes by duration (weekly, monthly, yearly, custom)
- Saves to `3. Resources/Reviews/` with appropriate subfolder
- Example: "Week 3 Review", "December 2025", "Q1 2026"

## MCP Integration with LLM

When using the MCP server with any LLM client:
1. The model has access to all note management tools
2. The model understands the PARA framework and can suggest where information should live
3. The model can help identify when ideas from daily notes should be promoted
4. The model can help maintain consistent tagging and organization

The model should:
- Suggest appropriate PARA categories for new information
- Help move and refine notes across the system
- Maintain consistent tagging across related notes
- Generate summaries and reviews when requested
