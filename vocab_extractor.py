"""
Vocabulary Extractor Module

This module provides functionality for extracting vocabulary sections from
markdown book review files. It recursively scans directories, parses vocabulary
entries in multiple formats, and generates consolidated output.

Classes:
    VocabEntry: Data class representing a single vocabulary entry
    VocabExtractor: Main class for extracting and processing vocabulary

Example:
    >>> extractor = VocabExtractor("/path/to/reviews")
    >>> entries = extractor.scan_directory()
    >>> extractor.save_consolidated_markdown("output.md")
"""

import os
import re
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Constants
DEFAULT_AUTHOR = "Unknown Author"
DEFAULT_SOURCE_TYPE = "Magazine"
MAX_HEADER_LINES = 10  # Number of lines to scan for title
VOCAB_SECTION_PATTERN = re.compile(r'^##\s+(Vocab(?:ulary)?)\s*$', re.MULTILINE | re.IGNORECASE)

# Patterns to skip (comments/notes that aren't vocabulary)
SKIP_PATTERNS = [
    r'^(Didn\'t|Did not|No|None|A few|Some|Most|Many)',  # Comment lines
    r'^(Note:|TODO:|FIXME:|To many|Too many)',  # Note markers
    r'^\d+\.',  # Numbered lists without proper vocab format
    r'^(I am|I was|I have|I will)',  # Personal comments
]


@dataclass
class VocabEntry:
    """
    Represents a single vocabulary entry extracted from a markdown file.
    
    Attributes:
        word: The vocabulary word or phrase
        part_of_speech: Grammatical category (n., v., adj., etc.) or None
        definition: The definition text or None if needs lookup
        example: Example usage of the word or None
        book_title: Title of the source book
        author: Author of the source book
        source_file: Filename where the entry was found
        needs_definition: Flag indicating if definition lookup is required
        language: ISO 639-1 language code (e.g., 'de', 'fr', 'es') or None for English
    """
    word: str
    part_of_speech: Optional[str] = None
    definition: Optional[str] = None
    example: Optional[str] = None
    book_title: str = ""
    author: str = DEFAULT_AUTHOR
    source_file: str = ""
    needs_definition: bool = False
    language: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Validate and normalize entry data after initialization."""
        self.word = self.word.strip()
        if self.definition:
            self.definition = self.definition.strip()
        if self.example:
            self.example = self.example.strip()


class VocabExtractor:
    """
    Extracts vocabulary entries from markdown book review files.
    
    This class provides methods to recursively scan directories for markdown files,
    parse vocabulary sections, extract book metadata, and generate consolidated output.
    
    Attributes:
        root_dir: Path object pointing to the directory to scan
        vocab_entries: List of extracted VocabEntry objects
        
    Example:
        >>> extractor = VocabExtractor("/path/to/reviews")
        >>> entries = extractor.scan_directory()
        >>> print(f"Found {len(entries)} vocabulary entries")
        >>> extractor.save_consolidated_markdown("vocab.md")
    """
    
    def __init__(self, root_dir: str) -> None:
        """
        Initialize the vocabulary extractor.
        
        Args:
            root_dir: Path to the root directory containing markdown files
            
        Raises:
            ValueError: If root_dir doesn't exist or isn't a directory
        """
        self.root_dir = Path(root_dir)
        if not self.root_dir.exists():
            raise ValueError(f"Directory does not exist: {root_dir}")
        if not self.root_dir.is_dir():
            raise ValueError(f"Not a directory: {root_dir}")
        self.vocab_entries: List[VocabEntry] = []
        self.parsing_issues: Dict[str, List[str]] = {}  # Track problematic lines by file
        
    def extract_title_and_author(self, content: str, filename: str) -> Tuple[str, str]:
        """
        Extract book title and author from markdown header.
        
        Attempts to parse the first level-1 header for title and author information.
        Supports formats:
        - # _Title_ by Author
        - # Title by Author  
        - # Month Year (for magazines)
        
        Args:
            content: Full markdown file content
            filename: Filename to use as fallback
            
        Returns:
            Tuple of (title, author). Uses filename as title fallback and
            DEFAULT_AUTHOR as author fallback if parsing fails.
        """
        lines = content.split('\n')
        
        for line in lines[:MAX_HEADER_LINES]:
            line = line.strip()
            if not line.startswith('#') or line.startswith('##'):
                continue
                
            # Remove the # and strip whitespace
            header = line.lstrip('#').strip()
            
            # Pattern: _Title_ by Author
            match = re.match(r'_(.+?)_\s+by\s+(.+?)(?:\s*$)', header)
            if match:
                return match.group(1), match.group(2)
            
            # Pattern: Title by Author (no italics)
            match = re.match(r'(.+?)\s+by\s+(.+?)(?:\s*$)', header)
            if match:
                return match.group(1), match.group(2)
            
            # Pattern: Month Year (magazines)
            if re.match(r'^[A-Za-z]+\s+\d{4}', header):
                return header, DEFAULT_SOURCE_TYPE
                
        # Fallback to filename
        title = filename.replace('-', ' ').replace('.md', '')
        return title, DEFAULT_AUTHOR
    
    @staticmethod
    def _clean_markdown_formatting(text: str) -> str:
        """
        Remove markdown formatting from text, except for example italics.
        
        Args:
            text: Text potentially containing markdown
            
        Returns:
            Cleaned text with markdown removed
        """
        # Remove list markers (-, *, +)
        text = re.sub(r'^\s*[-*+]\s+', '', text)
        # Remove bold markers
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'__(.+?)__', r'\1', text)
        # Note: We preserve single underscores for example extraction
        return text.strip()
    
    @staticmethod
    def _is_comment_line(line: str) -> bool:
        """
        Check if a line is a comment/note rather than vocabulary.
        
        Args:
            line: Line to check
            
        Returns:
            True if line appears to be a comment, False otherwise
        """
        line_clean = line.strip()
        
        for pattern in SKIP_PATTERNS:
            if re.match(pattern, line_clean, re.IGNORECASE):
                return True
        
        return False
    
    @staticmethod
    def _is_valid_word(word: str) -> bool:
        """
        Validate that a parsed word is actually a vocabulary word.
        
        Args:
            word: The word to validate
            
        Returns:
            True if valid, False if suspicious
        """
        word_clean = word.strip()
        
        # Too long (likely a sentence, not a word/phrase)
        # Reduced from 100 to 50 to catch biographical entries
        if len(word_clean) > 50:
            return False
        
        # Contains parentheses with non-POS content
        # Valid POS markers: n, v, adj, adv, noun, verb, adjective, adverb, prep, conj, pron, interj
        paren_content = re.search(r'\(([^)]+)\)', word_clean)
        if paren_content:
            content = paren_content.group(1).strip().lower().rstrip('.')
            valid_pos = ['n', 'v', 'adj', 'adv', 'noun', 'verb', 'adjective', 'adverb', 
                        'prep', 'preposition', 'conj', 'conjunction', 'pron', 'pronoun', 
                        'interj', 'interjection']
            if content not in valid_pos:
                # Not a valid POS marker, so this is likely a descriptor like (sorrel)
                return False
        
        # Contains a dash followed by a long definition (common pattern in problematic entries)
        # e.g., "ley line - a supposed straight line connecting..."
        dash_pattern = re.match(r'^[^-]+-\s+(.+)$', word_clean)
        if dash_pattern and len(dash_pattern.group(1)) > 20:
            return False
        
        # Contains dates or numbers (biographical info)
        if re.search(r'\d{4}|\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)', word_clean, re.IGNORECASE):
            return False
        
        # Contains biographical markers
        if re.search(r'(was a|is a|were|are)\s+(French|English|American|German|Italian|Spanish)', word_clean, re.IGNORECASE):
            return False
        
        # Contains semicolons (complex sentences/biographical notes)
        if ';' in word_clean:
            return False
        
        # Contains suspicious patterns
        if word_clean.count('"') > 1:  # Multiple quotes
            return False
        
        if word_clean.startswith('"') and not word_clean.endswith('"'):  # Unmatched quote
            return False
        
        # Starts with common sentence words (likely a comment)
        comment_starters = ['I ', 'The ', 'This ', 'That ', 'These ', 'Those ', 'It ', 'What ', 'To many', 'Too many', 'Most ', 'Aside ']
        for starter in comment_starters:
            if word_clean.startswith(starter):
                return False
        
        return True
    
    @staticmethod
    def _is_valid_definition(definition: str) -> bool:
        """
        Validate that a parsed definition is actually a definition, not a book excerpt.
        
        Args:
            definition: The definition to validate
            
        Returns:
            True if valid, False if suspicious
        """
        if not definition:
            return True  # Empty definitions are allowed (will be looked up)
        
        def_clean = definition.strip()
        
        # Definition is just a quoted sentence from the book
        if re.match(r'^"""[^"]+"""$', def_clean) or re.match(r'^"[^"]+"$', def_clean):
            return False
        
        # Definition starts with a quote (likely book excerpt)
        if def_clean.startswith('"""') or (def_clean.startswith('"') and def_clean.count('"') >= 2):
            return False
        
        return True
    
    def parse_vocab_entry(self, line: str, filename: str = "") -> Optional[Dict[str, Optional[str]]]:
        """
        Parse a single vocabulary line into its components.
        
        Supports multiple formats:
        - word (lang, pos.): definition _example_
        - word (lang): definition
        - word, pos. definition _example_
        - word, pos. definition
        - word, definition
        - word (standalone, needs definition lookup)
        
        Args:
            line: A single line from the vocabulary section
            filename: Optional filename for tracking parsing issues
            
        Returns:
            Dictionary with keys: word, pos, definition, example, language
            Returns None if line cannot be parsed or is empty
        """
        line = line.strip()
        if not line:
            return None
        
        # Skip comment lines
        if self._is_comment_line(line):
            logger.debug(f"Skipping comment line: {line}")
            return None
        
        # Clean markdown formatting from the line
        line = self._clean_markdown_formatting(line)
        
        # Skip lines that are only quoted sentences (book excerpts, not definitions)
        # e.g., """Most people find that that depends."""
        if re.match(r'^"""[^"]+"""$', line) or re.match(r'^"[^"]+"$', line):
            logger.debug(f"Skipping quoted sentence: {line}")
            return None
        
        # Extract example text (in _italics_) - must do this after cleaning other markdown
        example = None
        example_match = re.search(r'_(.+?)_', line)
        if example_match:
            example = example_match.group(1)
            # Remove example from line for further processing
            line = re.sub(r'_(.+?)_', '', line).strip()
        
        # Extract language code from parentheses (e.g., "word (de, n.):" or "word (fr):")
        language = None
        lang_pattern = re.match(r'^(.+?)\s*\(([a-z]{2})(?:,\s*([a-z]+\.?))?\)\s*[:-]?\s*(.*)$', line, re.IGNORECASE)
        if lang_pattern:
            word = lang_pattern.group(1).strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            language = lang_pattern.group(2).lower()
            pos = lang_pattern.group(3).rstrip('.') if lang_pattern.group(3) else None
            definition = lang_pattern.group(4).strip().rstrip('.') if lang_pattern.group(4) else None
            if definition and not self._is_valid_definition(definition):
                logger.warning(f"Skipping entry with invalid definition: {word}")
                return None
            return {
                'word': word,
                'pos': pos,
                'definition': definition if definition else None,
                'example': example,
                'language': language
            }
        
        # Pattern: word (pos.): definition or word (pos.) - definition
        # Only match actual parts of speech (n, v, adj, adv, etc.), not random words like "sorrel"
        # Must have a separator after the POS (: or -) to avoid matching descriptive parentheticals
        pos_pattern = re.match(r'^(.+?)\s*\((n\.?|v\.?|adj\.?|adv\.?|noun|verb|adjective|adverb|prep\.?|conj\.?|pron\.?|interj\.?)\)\s*[:-]\s*(.+?)\.?$', line, re.IGNORECASE)
        if pos_pattern:
            word = pos_pattern.group(1).strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            definition = pos_pattern.group(3).strip().rstrip('.')
            if not self._is_valid_definition(definition):
                logger.warning(f"Skipping entry with invalid definition: {word}")
                return None
            return {
                'word': word,
                'pos': pos_pattern.group(2).rstrip('.'),
                'definition': definition,
                'example': example,
                'language': None
            }
        
        # Pattern 1: word, pos. definition
        # Only match actual parts of speech, not random words
        pattern1 = re.match(r'^([^,]+),\s*(n\.?|v\.?|adj\.?|adv\.?|noun|verb|adjective|adverb|prep\.?|conj\.?|pron\.?|interj\.?)\s+(.+?)\.?$', line, re.IGNORECASE)
        if pattern1:
            word = pattern1.group(1).strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            definition = pattern1.group(3).strip().rstrip('.')
            if not self._is_valid_definition(definition):
                logger.warning(f"Skipping entry with invalid definition: {word}")
                return None
            return {
                'word': word,
                'pos': pattern1.group(2).rstrip('.'),
                'definition': definition,
                'example': example,
                'language': None
            }
        
        # Pattern 2: word, definition (no POS)
        # Exclude dashes in word field since dash is a stronger separator
        pattern2 = re.match(r'^([^,-]+),\s+(.+?)\.?$', line)
        if pattern2:
            word = pattern2.group(1).strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            definition = pattern2.group(2).strip().rstrip('.')
            if not self._is_valid_definition(definition):
                logger.warning(f"Skipping entry with invalid definition: {word}")
                return None
            return {
                'word': word,
                'pos': None,
                'definition': definition,
                'example': example,
                'language': None
            }
        
        # Pattern 3: word - definition (dash separator, no POS)
        pattern3 = re.match(r'^([^-]+)\s+-\s+(.+?)\.?$', line)
        if pattern3:
            word = pattern3.group(1).strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            definition = pattern3.group(2).strip().rstrip('.')
            if not self._is_valid_definition(definition):
                logger.warning(f"Skipping entry with invalid definition: {word}")
                return None
            return {
                'word': word,
                'pos': None,
                'definition': definition,
                'example': example,
                'language': None
            }
        
        # Pattern 4: Just a word (needs definition lookup)
        if re.match(r'^[A-Za-z\s\'-]+$', line):
            word = line.strip()
            if not self._is_valid_word(word):
                logger.warning(f"Skipping invalid word: {word}")
                return None
            return {
                'word': word,
                'pos': None,
                'definition': None,
                'example': example,
                'language': None
            }
        
        # Unable to parse
        logger.warning(f"Could not parse vocabulary line: {line}")
        if filename:
            if filename not in self.parsing_issues:
                self.parsing_issues[filename] = []
            self.parsing_issues[filename].append(line)
        return None
    
    def extract_vocab_from_file(self, file_path: Path) -> List[VocabEntry]:
        """
        Extract all vocabulary entries from a single markdown file.
        
        Args:
            file_path: Path to the markdown file
            
        Returns:
            List of VocabEntry objects extracted from the file
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            logger.error(f"Cannot decode file (not UTF-8): {file_path.name}")
            return []
        except PermissionError:
            logger.error(f"Permission denied: {file_path.name}")
            return []
        except Exception as e:
            logger.error(f"Error reading {file_path.name}: {e}")
            return []
        
        # Extract title and author
        title, author = self.extract_title_and_author(content, file_path.name)
        
        # Find vocabulary section
        match = VOCAB_SECTION_PATTERN.search(content)
        if not match:
            return []
        
        # Extract content after vocab header until next ## or end of file
        vocab_start = match.end()
        next_section = re.search(r'\n##\s+', content[vocab_start:])
        
        if next_section:
            vocab_content = content[vocab_start:vocab_start + next_section.start()]
        else:
            vocab_content = content[vocab_start:]
        
        # Parse each line in the vocab section
        entries = []
        for line in vocab_content.split('\n'):
            parsed = self.parse_vocab_entry(line, file_path.name)
            if parsed:
                entry = VocabEntry(
                    word=parsed['word'],
                    part_of_speech=parsed['pos'],
                    definition=parsed['definition'],
                    example=parsed['example'],
                    book_title=title,
                    author=author,
                    source_file=str(file_path.name),
                    needs_definition=(parsed['definition'] is None),
                    language=parsed.get('language')
                )
                entries.append(entry)
        
        return entries
    
    def scan_directory(self) -> List[VocabEntry]:
        """
        Recursively scan directory for markdown files and extract vocabulary.
        
        Returns:
            List of all VocabEntry objects found across all markdown files
        """
        # Find all markdown files recursively
        md_files = list(self.root_dir.rglob('*.md'))
        
        logger.info(f"Found {len(md_files)} markdown file(s)")
        
        for md_file in md_files:
            logger.info(f"Processing: {md_file.name}")
            entries = self.extract_vocab_from_file(md_file)
            if entries:
                logger.info(f"  Found {len(entries)} vocab entries")
                self.vocab_entries.extend(entries)
            else:
                logger.info(f"  No vocab entries found")
        
        return self.vocab_entries
    
    def save_consolidated_markdown(self, output_file: str = "consolidated_vocab.md") -> Path:
        """
        Save all vocabulary entries to a single consolidated markdown file.
        
        Entries are grouped by book for easy reference.
        
        Args:
            output_file: Filename for the output markdown file
            
        Returns:
            Path object pointing to the created file
            
        Raises:
            IOError: If unable to write the output file
        """
        output_path = self.root_dir / output_file
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("# Consolidated Vocabulary\n\n")
                f.write(f"Total entries: {len(self.vocab_entries)}\n\n")
                
                # Group by book
                by_book: Dict[str, List[VocabEntry]] = {}
                for entry in self.vocab_entries:
                    key = f"{entry.book_title} by {entry.author}"
                    if key not in by_book:
                        by_book[key] = []
                    by_book[key].append(entry)
                
                # Write entries grouped by book
                for book, entries in sorted(by_book.items()):
                    f.write(f"\n## {book}\n\n")
                    for entry in entries:
                        f.write(f"**{entry.word}**")
                        if entry.part_of_speech:
                            f.write(f" _{entry.part_of_speech}_")
                        f.write("\n")
                        
                        if entry.definition:
                            f.write(f"- {entry.definition}\n")
                        else:
                            f.write(f"- *[Definition needed]*\n")
                        
                        if entry.example:
                            f.write(f"- Example: _{entry.example}_\n")
                        
                        f.write("\n")
        except IOError as e:
            logger.error(f"Failed to write consolidated vocabulary: {e}")
            raise
        
        logger.info(f"Consolidated vocabulary saved to: {output_path}")
        return output_path


if __name__ == "__main__":
    """Command-line interface for testing the extractor."""
    import sys
    
    directory = sys.argv[1] if len(sys.argv) > 1 else "."
    
    try:
        extractor = VocabExtractor(directory)
        entries = extractor.scan_directory()
        
        logger.info(f"{'='*60}")
        logger.info(f"Total vocabulary entries extracted: {len(entries)}")
        logger.info(f"Entries needing definitions: {sum(1 for e in entries if e.needs_definition)}")
        logger.info(f"{'='*60}")
        
        # Save consolidated markdown
        extractor.save_consolidated_markdown()
    except ValueError as e:
        logger.error(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
