#!/usr/bin/env python3
"""MCP server for managing PARA (Projects, Areas, Resources, Archives) notebook systems."""

import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from fastmcp import FastMCP


# Configuration
NOTEBOOK_PATH = Path(os.getenv("PARA_NOTEBOOK_PATH", str(Path.home() / "Documents" / "MyNotebook")))

# PARA folder structure
PARA_FOLDERS = {
    "projects": "1. Projects",
    "areas": "2. Areas",
    "resources": "3. Resources",
    "archive": "4. Archive",
}

# Daily note template
DAILY_NOTE_TEMPLATE = """# {date}

## Today's Focus
-

## Planned
- [ ]

## Unplanned
-

---

## Notes

"""

# Initialize FastMCP server
mcp = FastMCP("PARA Notes")


def format_date(date: datetime) -> str:
    """Format date as YYYY-MM-DD."""
    return date.strftime("%Y-%m-%d")


def _read_note(note_path: str) -> str:
    """Read note contents (internal helper)."""
    full_path = NOTEBOOK_PATH / note_path
    return full_path.read_text(encoding="utf-8")


def _write_note(note_path: str, content: str) -> None:
    """Write note contents (internal helper)."""
    full_path = NOTEBOOK_PATH / note_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")


def move_note(source_path: str, dest_path: str) -> None:
    """Move a note from source to destination."""
    full_source = NOTEBOOK_PATH / source_path
    full_dest = NOTEBOOK_PATH / dest_path
    full_dest.parent.mkdir(parents=True, exist_ok=True)
    full_source.rename(full_dest)


def list_notes(folder_path: str) -> list[str]:
    """List all markdown notes in a folder."""
    full_path = NOTEBOOK_PATH / folder_path
    if not full_path.exists():
        return []
    return [f.name for f in full_path.iterdir() if f.is_file() and f.suffix == ".md"]


def search_notes_by_tag(tag: str) -> list[str]:
    """Search notes by tag across the entire notebook."""
    results = []
    search_tag = tag if tag.startswith("#") else f"#{tag}"

    def search_dir(dir_path: Path) -> None:
        for entry in dir_path.iterdir():
            if entry.is_dir():
                search_dir(entry)
            elif entry.is_file() and entry.suffix == ".md":
                content = entry.read_text(encoding="utf-8")
                if search_tag in content:
                    relative_path = entry.relative_to(NOTEBOOK_PATH)
                    results.append(str(relative_path))

    search_dir(NOTEBOOK_PATH)
    return results


def parse_date(date_str: str) -> datetime:
    """Parse a date string in YYYY-MM-DD format."""
    return datetime.strptime(date_str, "%Y-%m-%d")


def get_daily_notes_in_range(from_date: str, to_date: str) -> list[tuple[str, str]]:
    """Get all daily notes between two dates (inclusive).
    
    Returns list of tuples: (filename, content)
    """
    start = parse_date(from_date)
    end = parse_date(to_date)
    notes = []
    
    current = start
    while current <= end:
        date_str = format_date(current)
        note_path = f"{date_str}.md"
        full_path = NOTEBOOK_PATH / note_path
        
        if full_path.exists():
            content = full_path.read_text(encoding="utf-8")
            notes.append((note_path, content))
        
        current += timedelta(days=1)
    
    return notes


def summarize_daily_note(filename: str, content: str) -> dict[str, any]:
    """Extract key information from a daily note."""
    lines = content.split("\n")
    summary = {
        "filename": filename,
        "focus": [],
        "planned": [],
        "unplanned": [],
        "notes": [],
        "completed_tasks": [],
        "incomplete_tasks": [],
    }
    
    section = None
    for line in lines:
        line_stripped = line.strip()
        
        if "## Today's Focus" in line:
            section = "focus"
        elif "## Planned" in line:
            section = "planned"
        elif "## Unplanned" in line:
            section = "unplanned"
        elif "## Notes" in line:
            section = "notes"
        elif line_stripped.startswith("##") or line_stripped.startswith("---"):
            section = None
        elif section and line_stripped and not line_stripped.startswith("#"):
            summary[section].append(line_stripped)
            
            # Track completed vs incomplete tasks
            if section in ["planned", "unplanned"]:
                if line_stripped.startswith("- [x]") or line_stripped.startswith("[x]"):
                    summary["completed_tasks"].append(line_stripped)
                elif line_stripped.startswith("- [ ]") or line_stripped.startswith("[ ]"):
                    summary["incomplete_tasks"].append(line_stripped)
    
    return summary


def generate_period_summary(from_date: str, to_date: str, period_name: str) -> str:
    """Generate a comprehensive summary for a period of daily notes.
    
    Args:
        from_date: Start date in YYYY-MM-DD format
        to_date: End date in YYYY-MM-DD format
        period_name: Name of the period (e.g., "Week 3", "December 2025", "2025")
    
    Returns:
        Markdown-formatted summary content
    """
    notes = get_daily_notes_in_range(from_date, to_date)
    
    if not notes:
        return f"No daily notes found for {period_name}"
    
    # Collect all summaries
    all_summaries = []
    all_completed = []
    all_incomplete = []
    all_focus = []
    all_notes_highlights = []
    tags_found = set()
    
    for filename, content in notes:
        summary = summarize_daily_note(filename, content)
        all_summaries.append(summary)
        all_completed.extend(summary["completed_tasks"])
        all_incomplete.extend(summary["incomplete_tasks"])
        all_focus.extend(summary["focus"])
        
        # Collect note highlights (lines with ### headers or important markers)
        for note_line in summary["notes"]:
            if "###" in note_line or "**" in note_line or note_line.startswith("-"):
                all_notes_highlights.append((filename, note_line))
        
        # Extract tags from content
        tag_matches = re.findall(r'#[\w-]+', content)
        tags_found.update(tag_matches)
    
    # Remove common daily tags
    tags_found.discard("#daily")
    
    # Build summary content
    content = f"# {period_name} Review\n\n"
    content += f"**Period:** {from_date} to {to_date}\n"
    content += f"**Daily Notes:** {len(notes)}\n\n"
    
    # Statistics
    total_tasks = len(all_completed) + len(all_incomplete)
    completion_rate = (len(all_completed) / total_tasks * 100) if total_tasks > 0 else 0
    content += f"## Summary\n\n"
    content += f"- **Total Tasks:** {total_tasks}\n"
    content += f"- **Completed:** {len(all_completed)} ({completion_rate:.1f}%)\n"
    content += f"- **Incomplete:** {len(all_incomplete)}\n\n"
    
    # Focus Areas
    if all_focus:
        content += f"## Focus Areas\n\n"
        # Get unique focus items
        unique_focus = list(dict.fromkeys([f for f in all_focus if f and f != "-"]))
        for focus in unique_focus[:10]:  # Top 10
            content += f"- {focus}\n"
        content += "\n"
    
    # Key Accomplishments
    if all_completed:
        content += f"## Key Accomplishments\n\n"
        for task in all_completed[:15]:  # Top 15 completed tasks
            clean_task = task.replace("- [x]", "").replace("[x]", "").strip()
            content += f"- {clean_task}\n"
        if len(all_completed) > 15:
            content += f"\n...and {len(all_completed) - 15} more completed tasks\n"
        content += "\n"
    
    # Highlights from Notes
    if all_notes_highlights:
        content += f"## Highlights\n\n"
        for filename, highlight in all_notes_highlights[:10]:  # Top 10 highlights
            date = filename.replace(".md", "")
            clean_highlight = highlight.replace("###", "").strip()
            content += f"- **{date}:** {clean_highlight}\n"
        if len(all_notes_highlights) > 10:
            content += f"\n...and {len(all_notes_highlights) - 10} more highlights\n"
        content += "\n"
    
    # Incomplete Tasks to Review
    if all_incomplete:
        content += f"## Incomplete Tasks\n\n"
        for task in all_incomplete[:10]:  # Top 10 incomplete
            clean_task = task.replace("- [ ]", "").replace("[ ]", "").strip()
            content += f"- [ ] {clean_task}\n"
        if len(all_incomplete) > 10:
            content += f"\n...and {len(all_incomplete) - 10} more incomplete tasks\n"
        content += "\n"
    
    # Topics & Tags
    if tags_found:
        content += f"## Topics & Tags\n\n"
        sorted_tags = sorted(tags_found)
        content += " ".join(sorted_tags) + "\n\n"
    
    content += f"---\n\n"
    content += f"Generated: {format_date(datetime.now())}\n"
    
    return content


# Tool definitions using FastMCP decorators


@mcp.tool()
def initialize_notebook() -> str:
    """Initialize a new PARA notebook structure with all required folders.
    
    Creates the standard PARA folder structure:
    - 1. Projects
    - 2. Areas
    - 3. Resources
    - 4. Archive (with Projects and Areas subfolders)
    
    Also creates README files in each main folder.
    """
    folders_created = []
    
    # Create main PARA folders
    for key, folder_name in PARA_FOLDERS.items():
        folder_path = NOTEBOOK_PATH / folder_name
        folder_path.mkdir(parents=True, exist_ok=True)
        folders_created.append(folder_name)
        
        # Create README for each folder
        readme_content = ""
        if key == "projects":
            readme_content = """# Projects

Short-term efforts with a clear outcome or deadline. Once completed, move to Archive.

Each project should have:
- Clear objective
- Defined completion criteria
- Timeline or deadline
"""
        elif key == "areas":
            readme_content = """# Areas

Long-term responsibilities and ongoing areas of focus. These don't have an end date.

Examples:
- Health & Fitness
- Finances
- Career Development
- Hobbies
"""
        elif key == "resources":
            readme_content = """# Resources

Reference materials, guides, and information you want to keep for future use.

Examples:
- How-to guides
- Documentation
- Templates
- Learning materials
"""
        elif key == "archive":
            readme_content = """# Archive

Completed projects, inactive areas, and historical daily notes.

Structure:
- Projects/ - Completed projects
- Areas/ - Inactive or discontinued areas
- Daily Notes/ - Archived daily notes organized by year/month
"""
        
        readme_path = folder_path / "README.md"
        if not readme_path.exists():
            readme_path.write_text(readme_content, encoding="utf-8")
    
    # Create Archive subfolders
    archive_projects = NOTEBOOK_PATH / PARA_FOLDERS["archive"] / "Projects"
    archive_areas = NOTEBOOK_PATH / PARA_FOLDERS["archive"] / "Areas"
    archive_daily = NOTEBOOK_PATH / PARA_FOLDERS["archive"] / "Daily Notes"
    
    for subfolder in [archive_projects, archive_areas, archive_daily]:
        subfolder.mkdir(parents=True, exist_ok=True)
    
    folders_str = "\n".join(f"  - {folder}" for folder in folders_created)
    return f"Initialized PARA notebook structure:\n{folders_str}\n\nArchive subfolders:\n  - Projects\n  - Areas\n  - Daily Notes"


@mcp.tool()
def create_daily_note(date: str | None = None) -> str:
    """Create a new daily note with the standard template.
    
    Args:
        date: Date in YYYY-MM-DD format (optional, defaults to today)
    """
    date_str = date or format_date(datetime.now())
    content = DAILY_NOTE_TEMPLATE.format(date=date_str)
    note_path = f"{date_str}.md"
    _write_note(note_path, content)
    return f"Created daily note: {note_path}"


@mcp.tool()
def create_project(name: str, description: str, tags: str | None = None) -> str:
    """Create a new project in the Projects folder with a README.
    
    Args:
        name: Project name
        description: Brief project description
        tags: Comma-separated tags (optional)
    """
    project_path = f"{PARA_FOLDERS['projects']}/{name}"
    readme_path = f"{project_path}/README.md"

    tag_line = ""
    if tags:
        formatted_tags = " ".join(f"#{t.strip()}" for t in tags.split(","))
        tag_line = f"\n\nTags: {formatted_tags}"

    content = f"# {name}\n\n{description}{tag_line}\n"
    _write_note(readme_path, content)
    return f"Created project: {readme_path}"


@mcp.tool()
def create_area(name: str, description: str, tags: str | None = None) -> str:
    """Create a new area in the Areas folder with a README.
    
    Args:
        name: Area name
        description: Brief area description
        tags: Comma-separated tags (optional)
    """
    area_path = f"{PARA_FOLDERS['areas']}/{name}"
    readme_path = f"{area_path}/README.md"

    tag_line = ""
    if tags:
        formatted_tags = " ".join(f"#{t.strip()}" for t in tags.split(","))
        tag_line = f"\n\nTags: {formatted_tags}"

    content = f"# {name}\n\n{description}{tag_line}\n"
    _write_note(readme_path, content)
    return f"Created area: {readme_path}"


@mcp.tool()
def create_resource(name: str, content: str, tags: str | None = None) -> str:
    """Create a new resource note in the Resources folder.
    
    Args:
        name: Resource name or subfolder/name
        content: Resource content
        tags: Comma-separated tags (optional)
    """
    if not name.endswith(".md"):
        name += ".md"

    resource_path = f"{PARA_FOLDERS['resources']}/{name}"

    tag_line = ""
    if tags:
        formatted_tags = " ".join(f"#{t.strip()}" for t in tags.split(","))
        tag_line = f"\n\nTags: {formatted_tags}"

    full_content = f"{content}{tag_line}\n"
    _write_note(resource_path, full_content)
    return f"Created resource: {resource_path}"


@mcp.tool()
def move_to_archive(source_path: str, archive_path: str | None = None) -> str:
    """Move a project or area to the Archive folder.
    
    Args:
        source_path: Relative path from notebook root (e.g., '1. Projects/MyProject')
        archive_path: Destination path in Archive (optional, defaults to same structure)
    """
    source = Path(source_path)
    
    if archive_path:
        dest_path = archive_path
    else:
        # Preserve the parent folder structure (Projects/Areas) in the archive
        # E.g., "1. Projects/foo" -> "4. Archive/Projects/foo"
        parent_folder = source.parent.name  # Gets "1. Projects" or "2. Areas"
        base_name = source.name
        
        # Strip the number prefix from parent folder for cleaner archive structure
        if parent_folder.startswith(("1. ", "2. ")):
            parent_folder = parent_folder[3:]  # "1. Projects" -> "Projects"
        
        dest_path = f"{PARA_FOLDERS['archive']}/{parent_folder}/{base_name}"

    move_note(source_path, dest_path)
    return f"Moved {source_path} to {dest_path}"


@mcp.tool()
def read_note(note_path: str) -> str:
    """Read the contents of a note.
    
    Args:
        note_path: Relative path from notebook root
    """
    full_path = NOTEBOOK_PATH / note_path
    return full_path.read_text(encoding="utf-8")


@mcp.tool()
def update_note(note_path: str, content: str, mode: str = "append") -> str:
    """Update or append content to an existing note.
    
    Args:
        note_path: Relative path from notebook root
        content: Content to write or append
        mode: Write mode - 'overwrite' or 'append' (default: append)
    """
    if mode == "append":
        existing_content = _read_note(note_path)
        full_content = existing_content + "\n" + content
    else:
        full_content = content

    _write_note(note_path, full_content)
    return f"Updated note: {note_path} ({mode})"


@mcp.tool()
def list_notes(folder: str, subfolder: str | None = None) -> str:
    """List all notes in a specific PARA folder.
    
    Args:
        folder: PARA folder to list (projects, areas, resources, archive, daily)
        subfolder: Optional subfolder path
    """
    if folder == "daily":
        folder_path = ""
    else:
        folder_path = PARA_FOLDERS[folder]

    if subfolder:
        folder_path = str(Path(folder_path) / subfolder)

    notes = list_notes(folder_path)
    if notes:
        return "\n".join(notes)
    else:
        return f"No notes found in {folder_path}"


@mcp.tool()
def search_by_tag(tag: str) -> str:
    """Search notes by tag across the entire notebook.
    
    Args:
        tag: Tag to search for (with or without #)
    """
    results = search_notes_by_tag(tag)
    if results:
        return f"Found {len(results)} notes with tag {tag}:\n" + "\n".join(results)
    else:
        return f"No notes found with tag {tag}"


@mcp.tool()
def add_tags(note_path: str, tags: str) -> str:
    """Add tags to an existing note.
    
    Args:
        note_path: Relative path from notebook root
        tags: Comma-separated tags to add
    """
    content = _read_note(note_path)
    formatted_tags = " ".join(f"#{t.strip()}" for t in tags.split(","))

    # Check if note already has a tags section
    if "\nTags:" in content or "\n#tags:" in content:
        # Append to existing tags
        updated_content = re.sub(r"(\n(?:Tags|#tags):.*)", rf"\1 {formatted_tags}", content)
    else:
        # Add new tags section at the end
        updated_content = f"{content}\n\nTags: {formatted_tags}\n"

    _write_note(note_path, updated_content)
    return f"Added tags to {note_path}: {formatted_tags}"


@mcp.tool()
def archive_daily_notes(from_date: str, to_date: str) -> str:
    """Archive a range of daily notes with a summary README.
    
    Args:
        from_date: Start date in YYYY-MM-DD format
        to_date: End date in YYYY-MM-DD format
    """
    # Get all daily notes in range
    notes = get_daily_notes_in_range(from_date, to_date)
    
    if not notes:
        return f"No daily notes found between {from_date} and {to_date}"
    
    # Parse dates for folder structure
    start_date = parse_date(from_date)
    year = start_date.year
    month = start_date.strftime("%m")
    
    # Create destination path
    date_range = f"{from_date}_to_{to_date}"
    archive_base = f"{PARA_FOLDERS['archive']}/Daily Notes/{year}/{month}/{date_range}"
    
    # Move notes
    for filename, content in notes:
        dest_path = f"{archive_base}/{filename}"
        move_note(filename, dest_path)
    
    # Generate comprehensive summary using the summary tool
    period_name = f"Archived: {from_date} to {to_date}"
    summary_content = generate_period_summary(from_date, to_date, period_name)
    
    # Add archive-specific header
    readme_content = f"# Archived Daily Notes — {from_date} to {to_date}\n\n"
    readme_content += f"This folder contains {len(notes)} daily notes archived from the root workspace.\n\n"
    readme_content += "---\n\n"
    readme_content += summary_content
    
    readme_path = f"{archive_base}/README.md"
    _write_note(readme_path, readme_content)
    
    return f"Archived {len(notes)} daily notes to {archive_base} with summary README"


@mcp.tool()
def create_review(from_date: str, to_date: str, review_name: str | None = None) -> str:
    """Generate a comprehensive review/summary for a date range of daily notes.
    
    Can be used for weekly, monthly, yearly, or custom period reviews.
    
    Args:
        from_date: Start date in YYYY-MM-DD format
        to_date: End date in YYYY-MM-DD format
        review_name: Optional name for the review (e.g., "Week 3", "December 2025", "Q1 2026")
                     If not provided, will use the date range
    """
    # Auto-generate review name if not provided
    if not review_name:
        review_name = f"{from_date} to {to_date}"
    
    # Generate summary
    summary_content = generate_period_summary(from_date, to_date, review_name)
    
    # Determine appropriate subfolder based on date range
    start = parse_date(from_date)
    end = parse_date(to_date)
    days_diff = (end - start).days + 1
    year = start.year
    
    # Auto-categorize based on duration
    if days_diff <= 7:
        # Weekly review
        week_num = start.isocalendar()[1]
        review_path = f"{PARA_FOLDERS['resources']}/Reviews/Weekly/{year}/Week-{week_num:02d}-{from_date}.md"
    elif days_diff <= 31:
        # Monthly review
        month_name = start.strftime("%B")
        review_path = f"{PARA_FOLDERS['resources']}/Reviews/Monthly/{year}/{start.month:02d}-{month_name}.md"
    elif days_diff >= 365:
        # Yearly review
        review_path = f"{PARA_FOLDERS['resources']}/Reviews/Yearly/{year}-Year-Review.md"
    else:
        # Custom period review
        review_path = f"{PARA_FOLDERS['resources']}/Reviews/Custom/{from_date}_to_{to_date}.md"
    
    _write_note(review_path, summary_content)
    
    return f"Created review: {review_path}"


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()

