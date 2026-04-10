"""
CSV Generator Module

This module provides functionality for generating Anki-compatible CSV files
from vocabulary entries. It formats flashcards with HTML, creates intelligent
tags, and handles special characters properly.

Classes:
    AnkiCSVGenerator: Main class for generating Anki CSV files

Example:
    >>> from vocab_extractor import VocabEntry
    >>> entries = [...]  # List of VocabEntry objects
    >>> generator = AnkiCSVGenerator(entries)
    >>> generator.generate_csv("anki_vocab.csv")
"""

import csv
import logging
from pathlib import Path
from typing import List
from vocab_extractor import VocabEntry

# Configure logging
logger = logging.getLogger(__name__)

# Constants
DEFAULT_CSV_FILENAME = "anki_vocab.csv"
MAX_TAG_LENGTH = 40  # Maximum characters for tag names


class AnkiCSVGenerator:
    """
    Generates Anki-compatible CSV files from vocabulary entries.
    
   This class transforms vocabulary entries into HTML-formatted flashcards
    suitable for import into Anki. Each card includes the word, definition,
    example usage, source attribution, and intelligent tags.
    
    Attributes:
        vocab_entries: List of VocabEntry objects to convert to flashcards
        
    Example:
        >>> generator = AnkiCSVGenerator(vocab_entries)
        >>> csv_path = generator.generate_csv("my_cards.csv")
        >>> print(f"Created {csv_path}")
    """
    
    def __init__(self, vocab_entries: List[VocabEntry]) -> None:
        """
        Initialize the CSV generator.
        
        Args:
            vocab_entries: List of VocabEntry objects to convert
        """
        self.vocab_entries = vocab_entries
    
    def generate_front(self, entry: VocabEntry) -> str:
        """
        Generate the front (question side) of the flashcard.
        
        Includes the word and part of speech only.
        
        Args:
            entry: VocabEntry object
            
       Returns:
            HTML-formatted front text
        """
        front = f"<b>{entry.word}</b>"
        
        if entry.part_of_speech:
            front += f" <i>({entry.part_of_speech})</i>"
        
        return front
    
    def generate_back(self, entry: VocabEntry) -> str:
        """
        Generate the back (answer side) of the flashcard.
        
        Includes definition, example usage, and full source attribution.
        
        Args:
            entry: VocabEntry object
            
        Returns:
            HTML-formatted back text
        """
        back_parts = []
        
        # Definition
        if entry.definition:
            back_parts.append(entry.definition)
            
            # Add tag if automatically imported
            if entry.needs_definition:
                back_parts.append("<br><br><i>(Automatically imported)</i>")
        else:
            back_parts.append("[No definition available]")
        
        # Example usage
        if entry.example:
            back_parts.append(f"<br><br><b>Example:</b> <i>{entry.example}</i>")
        
        # Source information
        back_parts.append(
            f"<br><br><small><b>Source:</b> {entry.book_title} "
            f"by {entry.author}</small>"
        )
        
        return "".join(back_parts)
    
    def generate_tags(self, entry: VocabEntry) -> str:
        """
        Generate space-separated tags for the flashcard.
        
        Tags help organize and filter cards in Anki by vocabulary,
        author, book, and part of speech.
        
        Args:
            entry: VocabEntry object
            
        Returns:
            Space-separated tag string
        """
        tags = ["vocabulary"]
        
        # Add author tag (sanitized)
        author_tag = self._sanitize_tag(entry.author)
        if author_tag:
            tags.append(f"author::{author_tag}")
        
        # Add book tag (sanitized and truncated)
        book_tag = self._sanitize_tag(entry.book_title[:MAX_TAG_LENGTH])
        if book_tag:
            tags.append(f"book::{book_tag}")
        
        # Add POS tag if available
        if entry.part_of_speech:
            pos_tag = self._sanitize_tag(entry.part_of_speech)
            if pos_tag:
                tags.append(f"pos::{pos_tag}")
        
        # Add language tag if not English
        if entry.language:
            tags.append(f"lang::{entry.language.lower()}")
        
        # Add auto-imported tag if definition was looked up
        if entry.needs_definition and entry.definition:
            tags.append("auto_imported")
        
        return " ".join(tags)
    
    @staticmethod
    def _sanitize_tag(text: str) -> str:
        """
        Sanitize text for use as an Anki tag.
        
        Removes or replaces characters that aren't valid in Anki tags.
        
        Args:
            text: Raw text to sanitize
            
        Returns:
            Sanitized tag text
        """
        # Replace spaces with underscores, remove problematic characters
        sanitized = text.replace(' ', '_')
        sanitized = sanitized.replace(',', '').replace(':', '').replace('"', '')
        return sanitized.strip('_')
    
    def generate_csv(self, output_file: str = DEFAULT_CSV_FILENAME) -> Path:
        """
        Generate the Anki CSV file.
        
        Creates a CSV file with three columns: Front, Back, Tags.
        Only includes entries that have definitions.
        
        Args:
            output_file: Name of the output CSV file
            
        Returns:
            Path object pointing to the generated CSV file
            
        Raises:
            IOError: If unable to write the CSV file
        """
        output_path = Path(output_file)
        
        cards_created = 0
        cards_skipped = 0
        
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(
                    csvfile,
                    delimiter=',',
                    quotechar='"',
                    quoting=csv.QUOTE_MINIMAL
                )
                
                for entry in self.vocab_entries:
                    # Skip entries without definitions
                    if not entry.definition:
                        logger.info(f"Skipping '{entry.word}' - no definition available")
                        cards_skipped += 1
                        continue
                    
                    front = self.generate_front(entry)
                    back = self.generate_back(entry)
                    tags = self.generate_tags(entry)
                    
                    writer.writerow([front, back, tags])
                    cards_created += 1
                    
        except IOError as e:
            logger.error(f"Failed to write CSV file: {e}")
            raise
        
        logger.info(f"Anki CSV file generated: {output_path}")
        logger.info(f"Total cards: {cards_created}")
        logger.info(f"Skipped (no definition): {cards_skipped}")
        
        return output_path
    
    @staticmethod
    def generate_import_instructions() -> str:
        """
        Generate instructions for importing the CSV file into Anki.
        
        Returns:
            Formatted multi-line instruction text
        """
        return """
=============================================================================
ANKI IMPORT INSTRUCTIONS
=============================================================================

1. Open Anki
2. Click "Import File" (File → Import)
3. Select the generated CSV file
4. Configure import settings:
   - Type: Basic (and reversed card)
   - Deck: Choose your target deck
   - Fields separated by: Comma
   - Allow HTML in fields: YES (important!)
   - Field mapping:
     Field 1 → Front
     Field 2 → Back
     Field 3 → Tags
5. Click "Import"

Your vocabulary flashcards will now be available in Anki!

TIPS:
- The cards include HTML formatting for better readability
- Tags are organized by author, book, and part of speech
- Cards marked "auto_imported" had their definitions fetched automatically
- You can edit any card in Anki after importing

=============================================================================
"""

    def generate_missing_definitions_report(self, output_file: str = "missing_definitions.md") -> Path:
        """
        Generate a report of all words that are missing definitions.
        
        This creates a markdown file listing all vocabulary words that don't have
        definitions, along with their source books/files. This makes it easy to
        identify which words need definitions added.
        
        Args:
            output_file: Name of the output report file (default: missing_definitions.md)
            
        Returns:
            Path object pointing to the generated report file, or None if no missing definitions
        """
        # Filter entries without definitions
        missing_entries = [e for e in self.vocab_entries if not e.definition]
        
        if not missing_entries:
            logger.info("No missing definitions - all words have definitions!")
            return None
        
        output_path = Path(output_file)
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                # Write header
                f.write("# Missing Definitions Report\n\n")
                f.write(f"**Total words missing definitions:** {len(missing_entries)}\n\n")
                f.write("This report lists all vocabulary words that don't have definitions. ")
                f.write("Add definitions to these words in your source files, then re-run the converter.\n\n")
                f.write("---\n\n")
                
                # Group by source book for easier reference
                by_book = {}
                for entry in missing_entries:
                    book_key = f"{entry.book_title} by {entry.author}"
                    if book_key not in by_book:
                        by_book[book_key] = []
                    by_book[book_key].append(entry)
                
                # Write entries grouped by book
                for book_key in sorted(by_book.keys()):
                    entries = by_book[book_key]
                    f.write(f"## {book_key}\n\n")
                    f.write(f"**Source file(s):** {', '.join(set(e.source_file for e in entries))}\n\n")
                    
                    for entry in sorted(entries, key=lambda e: e.word.lower()):
                        f.write(f"- **{entry.word}**")
                        if entry.part_of_speech:
                            f.write(f" *({entry.part_of_speech})*")
                        if entry.example:
                            f.write(f"\n  - Example: *{entry.example}*")
                        f.write("\n")
                    
                    f.write("\n")
                
                # Write footer with instructions
                f.write("---\n\n")
                f.write("## How to Add Definitions\n\n")
                f.write("1. Open the source markdown file listed for each book\n")
                f.write("2. Locate the vocabulary entry (look for the word under the ## Vocabulary section)\n")
                f.write("3. Add the definition in one of these formats:\n")
                f.write("   - `**word** (pos.) - definition`\n")
                f.write("   - `- **word** (pos.): definition`\n")
                f.write("   - `**word**: definition`\n")
                f.write("4. Save the file and re-run the converter\n\n")
                f.write("Alternatively, you can skip the definition lookup with `--skip-lookup` ")
                f.write("and these words won't be included in the Anki CSV.\n")
                
            logger.info(f"Missing definitions report generated: {output_path}")
            logger.info(f"Words missing definitions: {len(missing_entries)}")
            
            return output_path
            
        except IOError as e:
            logger.error(f"Failed to write missing definitions report: {e}")
            raise


if __name__ == "__main__":
    """Command-line interface for testing the CSV generator."""
    from vocab_extractor import VocabEntry
    
    # Create sample test entries
    test_entries = [
        VocabEntry(
            word="equerry",
            part_of_speech="n.",
            definition="an officer of the British royal household who attends or assists members of the royal family",
            example=None,
            book_title="The Uncommon Reader",
            author="Alan Bennett",
            source_file="Bennett-The-Uncommon-Reader.md",
            needs_definition=False
        ),
        VocabEntry(
            word="googly",
            part_of_speech="n.",
            definition="an off break bowled with an apparent leg-break action",
            example="bowled them a googly",
            book_title="The Uncommon Reader",
            author="Alan Bennett",
            source_file="Bennett-The-Uncommon-Reader.md",
            needs_definition=False
        )
    ]
    
    generator = AnkiCSVGenerator(test_entries)
    output_file = generator.generate_csv("test_anki.csv")
    
    print("\n" + generator.generate_import_instructions())
