# PARA Notes MCP Server

A Model Context Protocol (MCP) server for managing PARA (Projects, Areas, Resources, Archives) notebook systems.

## Features

- **Daily Notes**: Create daily notes with a standard template
- **Project Management**: Create and organize projects with README files
- **Area Management**: Create and track ongoing areas of responsibility
- **Resource Organization**: Store and categorize reference materials
- **Archiving**: Move completed projects/areas to archives
- **Tagging System**: Search and organize notes with tags
- **Note Operations**: Read, update, list, and search notes

## Installation

### From GitHub

```bash
# Clone the repository
git clone https://github.com/sudoecho1/para-notes-mcp.git
cd para-notes-mcp

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install the package
pip install -e .
```

### Using pipx (recommended for system-wide installation)

```bash
pipx install git+https://github.com/sudoecho1/para-notes-mcp.git
```

### From PyPI (once published)

```bash
pip install para-notes-mcp
```

## Configuration

Set the notebook path via environment variable:

```bash
export PARA_NOTEBOOK_PATH="/path/to/your/notebook"
```

### MCP Client Configuration

#### Claude Desktop (macOS)

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "para-notes": {
      "command": "/full/path/to/para-notes-mcp/venv/bin/para-notes-mcp",
      "env": {
        "PARA_NOTEBOOK_PATH": "/mnt/smb/MyNotebook"
      }
    }
  }
}
```

#### Claude Desktop (Windows)

Add to `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "para-notes": {
      "command": "C:\\path\\to\\para-notes-mcp\\venv\\Scripts\\para-notes-mcp.exe",
      "env": {
        "PARA_NOTEBOOK_PATH": "C:\\Users\\YourName\\Documents\\MyNotebook"
      }
    }
  }
}
```

#### Claude Desktop (Linux)

Add to `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "para-notes": {
      "command": "/home/yourusername/git/Para-Notes-MCP/venv/bin/para-notes-mcp",
      "env": {
        "PARA_NOTEBOOK_PATH": "/mnt/smb/MyNotebook"
      }
    }
  }
}
```

**Note:** If installed with `pipx`, you can use just `para-notes-mcp` instead of the full path.

### Adding PARA Framework Context

Different LLM clients handle MCP configuration differently. Choose the approach that matches your setup:

#### VS Code + GitHub Copilot

Create a `.github/copilot-instructions.md` file in your notebook workspace root. This file is automatically loaded by Copilot and provides context about your PARA methodology and available MCP tools.

Example:
```markdown
# PARA Notes MCP Server

Your notebook uses the PARA method:
- P – Projects: Short-term efforts with clear outcomes
- A – Areas: Long-term responsibilities
- R – Resources: Reference materials
- A – Archives: Completed/inactive items

## Available MCP Tools
- `create_daily_note`, `create_project`, `create_area`, `create_resource`
- `search_by_tag`, `add_tags`, `list_notes`
- `read_note`, `update_note`
- `move_to_archive`, `archive_daily_notes`, `create_review`
```

Then configure MCP in `.vscode/mcp.json`:
```json
{
  "servers": {
    "para-notes": {
      "type": "stdio",
      "command": "/path/to/para-notes-mcp/venv/bin/para-notes-mcp",
      "env": {
        "PARA_NOTEBOOK_PATH": "/path/to/your/notebook"
      }
    }
  }
}
```

#### Claude Desktop

For Claude Desktop, you can add the framework context via system prompt configuration. Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "para-notes": {
      "command": "/path/to/para-notes-mcp/venv/bin/para-notes-mcp",
      "env": {
        "PARA_NOTEBOOK_PATH": "/path/to/your/notebook"
      }
    }
  },
  "systemPrompt": "[Include PARA framework context here]"
}
```

Reference the included `src/para_notes_mcp/para-framework.prompt.md` for detailed framework documentation.

#### Other MCP Clients

For other clients supporting MCP protocol, configure the stdio command and environment variables similar to Claude Desktop. Refer to your client's documentation for how to provide context/instructions.

## Available Tools

### `create_daily_note`
Create a new daily note with the standard template.

**Parameters:**
- `date` (optional): Date in YYYY-MM-DD format (defaults to today)

### `create_project`
Create a new project in the Projects folder with a README.

**Parameters:**
- `name` (required): Project name
- `description` (required): Brief project description
- `tags` (optional): Comma-separated tags

### `create_area`
Create a new area in the Areas folder with a README.

**Parameters:**
- `name` (required): Area name
- `description` (required): Brief area description
- `tags` (optional): Comma-separated tags

### `create_resource`
Create a new resource note in the Resources folder.

**Parameters:**
- `name` (required): Resource name or subfolder/name
- `content` (required): Resource content
- `tags` (optional): Comma-separated tags

### `move_to_archive`
Move a project or area to the Archive folder.

**Parameters:**
- `sourcePath` (required): Relative path from notebook root
- `archivePath` (optional): Destination path in Archive

### `read_note`
Read the contents of a note.

**Parameters:**
- `notePath` (required): Relative path from notebook root

### `update_note`
Update or append content to an existing note.

**Parameters:**
- `notePath` (required): Relative path from notebook root
- `content` (required): Content to write or append
- `mode` (optional): "overwrite" or "append" (default: append)

### `list_notes`
List all notes in a specific PARA folder.

**Parameters:**
- `folder` (required): One of: "projects", "areas", "resources", "archive", "daily"
- `subfolder` (optional): Optional subfolder path

### `search_by_tag`
Search notes by tag across the entire notebook.

**Parameters:**
- `tag` (required): Tag to search for (with or without #)

### `add_tags`
Add tags to an existing note.

**Parameters:**
- `notePath` (required): Relative path from notebook root
- `tags` (required): Comma-separated tags to add

### `archive_daily_notes`
Archive a range of daily notes with a summary README.

**Parameters:**
- `fromDate` (required): Start date in YYYY-MM-DD format
- `toDate` (required): End date in YYYY-MM-DD format

### `create_review`
Generate a comprehensive review/summary for a date range of daily notes.

**Parameters:**
- `fromDate` (required): Start date in YYYY-MM-DD format
- `toDate` (required): End date in YYYY-MM-DD format
- `reviewName` (optional): Name for the review (e.g., "Week 3", "December 2025")

## Usage Examples

### Create Today's Daily Note
```typescript
{
  "tool": "create_daily_note"
}
```

### Create a New Project
```typescript
{
  "tool": "create_project",
  "arguments": {
    "name": "Website Redesign",
    "description": "Redesign company website with modern UI/UX",
    "tags": "web,design,urgent"
  }
}
```

### Archive a Completed Project
```typescript
{
  "tool": "move_to_archive",
  "arguments": {
    "sourcePath": "1. Projects/Website Redesign"
  }
}
```

### Search by Tag
```typescript
{
  "tool": "search_by_tag",
  "arguments": {
    "tag": "surfing"
  }
}
```

## Development

After making changes to the code:

```bash
# Reinstall the package to register new tools
pip install -e . --force-reinstall --no-deps
```

**Note:** When you add new `@mcp.tool()` decorated functions, you must reinstall the package for them to be registered with the MCP server.

## License

MIT
