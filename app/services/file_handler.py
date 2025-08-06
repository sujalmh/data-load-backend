import os
import re
from pathlib import Path
from typing import List

class MarkdownTableExtractor:
    """Service to extract tables from markdown files and save them separately."""

    def extract_tables_from_file(self, markdown_file_path: str, output_folder: str = None) -> List[str]:
        """
        Extract all tables from a markdown file and save them as separate files.

        Args:
            markdown_file_path: Path to the source markdown file.
            output_folder: Folder to save extracted tables.
                           Defaults to a new folder next to the source file.

        Returns:
            A list of paths to the created table files.
        """
        source_path = Path(markdown_file_path)
        if not source_path.is_file():
            raise FileNotFoundError(f"File not found: {markdown_file_path}")

        with source_path.open('r', encoding='utf-8') as file:
            content = file.read()

        if output_folder is None:
            output_folder = source_path.parent / f"{source_path.stem}_tables"
        
        output_path = Path(output_folder)
        output_path.mkdir(exist_ok=True)

        tables = self._find_tables(content)
        created_files = []

        for i, table_content in enumerate(tables, 1):
            table_filename = f"table_{i:02d}.md"
            table_filepath = output_path / table_filename
            
            with table_filepath.open('w', encoding='utf-8') as table_file:
                table_file.write(table_content.strip() + '\n')
            
            created_files.append(str(table_filepath))
        
        return created_files

    def _find_tables(self, content: str) -> List[str]:
        """Find all table blocks in markdown content."""
        tables = []
        lines = content.split('\n')
        current_table_lines = []
        in_table = False

        for line in lines:
            if self._is_table_row(line):
                if not in_table:
                    in_table = True
                current_table_lines.append(line)
            else:
                if in_table:
                    if self._is_valid_table(current_table_lines):
                        tables.append('\n'.join(current_table_lines))
                    current_table_lines = []
                    in_table = False
        
        if in_table and self._is_valid_table(current_table_lines):
            tables.append('\n'.join(current_table_lines))

        return tables

    def _is_table_row(self, line: str) -> bool:
        """Check if a line appears to be part of a markdown table."""
        stripped = line.strip()
        return stripped.startswith('|') and stripped.endswith('|')

    def _is_valid_table(self, table_lines: List[str]) -> bool:
        """Validate that the lines form a proper table with a header separator."""
        if len(table_lines) < 2:
            return False
        
        # The second line must be a separator line, e.g., |---|---|
        separator_line = table_lines[1].strip()
        return bool(re.match(r'^\|(?:\s*:?-+:?\s*\|)+$', separator_line))

def extract_markdown_tables(file_path: str, output_folder: str = None) -> List[str]:
    """
    Convenience function to extract tables from a markdown file.

    Args:
        file_path: Path to the markdown file.
        output_folder: Optional path to the output folder.

    Returns:
        A list of paths to the created table files.
    """
    extractor = MarkdownTableExtractor()
    return extractor.extract_tables_from_file(file_path, output_folder)