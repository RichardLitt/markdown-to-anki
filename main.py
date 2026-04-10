#!/usr/bin/env python3
"""
Markdown to Anki Vocabulary Converter

Main orchestrator script that coordinates vocabulary extraction, definition lookup,
and Anki flashcard generation from markdown book review files.

This script provides a complete pipeline:
    1. Recursively scans directories for markdown book review files
    2. Extracts vocabulary sections with multiple format support
    3. Looks up missing definitions using online dictionary API
    4. Generates a consolidated vocabulary markdown file
    5. Creates an Anki-compatible CSV file for import

Usage:
    python main.py sample_books/
    python main.py /path/to/reviews --skip-lookup
    python main.py . --output-csv my_vocab.csv --rate-limit 1.0

Author: Richard
License: MIT
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List

from vocab_extractor import VocabExtractor, VocabEntry
from definition_lookup import DefinitionLookup
from csv_generator import AnkiCSVGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)


def print_banner() -> None:
    """Print application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           MARKDOWN TO ANKI VOCABULARY CONVERTER              ║
║                                                              ║
║         Extract vocabulary from book reviews and             ║
║           generate Anki flashcards automatically             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_step(step_num: int, total_steps: int, description: str) -> None:
    """
    Print a formatted step indicator.
    
    Args:
        step_num: Current step number
        total_steps: Total number of steps
        description: Description of the step
    """
    logger.info(f"\n{'='*70}")
    logger.info(f"STEP {step_num}/{total_steps}: {description}")
    logger.info('='*70)


def parse_arguments() -> argparse.Namespace:
    """
    Parse and validate command-line arguments.
    
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='Extract vocabulary from markdown book reviews and generate Anki flashcards',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s sample_books/
  %(prog)s . --skip-lookup
  %(prog)s /path/to/reviews --output-csv my_vocab.csv --rate-limit 1.0
        """
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory to scan for markdown files (default: current directory)'
    )
    parser.add_argument(
        '--skip-lookup',
        action='store_true',
        help='Skip automatic definition lookup for words without definitions'
    )
    parser.add_argument(
        '--output-vocab',
        default='consolidated_vocab.md',
        metavar='FILE',
        help='Output filename for consolidated vocabulary markdown (default: consolidated_vocab.md)'
    )
    parser.add_argument(
        '--output-csv',
        default='anki_vocab.csv',
        metavar='FILE',
        help='Output filename for Anki CSV file (default: anki_vocab.csv)'
    )
    parser.add_argument(
        '--rate-limit',
        type=float,
        default=0.5,
        metavar='SECONDS',
        help='Delay between API requests in seconds (default: 0.5)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose debug output'
    )
    
    args = parser.parse_args()
    
    # Validate rate limit
    if args.rate_limit < 0:
        parser.error("--rate-limit must be non-negative")
    
    return args


def main() -> int:
    """
    Main orchestrator function.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    args = parse_arguments()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Print banner
    print_banner()
    
    # Validate directory
    directory = Path(args.directory)
    if not directory.exists():
        logger.error(f"Error: Directory '{directory}' does not exist!")
        return 1
    
    if not directory.is_dir():
        logger.error(f"Error: '{directory}' is not a directory!")
        return 1
    
    logger.info(f"Working directory: {directory.absolute()}\n")
    
    total_steps = 5 if not args.skip_lookup else 4
    
    try:
        # STEP 1: Extract vocabulary from markdown files
        print_step(1, total_steps, "Extracting vocabulary from markdown files")
        
        extractor = VocabExtractor(str(directory))
        vocab_entries = extractor.scan_directory()
        
        if not vocab_entries:
            logger.info("\nNo vocabulary entries found!")
            logger.info("Make sure your markdown files have '## Vocabulary' or '## Vocab' sections.")
            return 0
        
        logger.info(f"\n✓ Extracted {len(vocab_entries)} vocabulary entries")
        entries_needing_defs = sum(1 for e in vocab_entries if e.needs_definition)
        logger.info(f"  - {len(vocab_entries) - entries_needing_defs} entries with definitions")
        logger.info(f"  - {entries_needing_defs} entries needing definitions")
        
        # STEP 2: Look up missing definitions
        step_offset = 0
        if not args.skip_lookup and entries_needing_defs > 0:
            print_step(2, total_steps, f"Looking up {entries_needing_defs} missing definitions")
            
            lookup_service = DefinitionLookup(rate_limit_delay=args.rate_limit)
            
            # Get entries that need definitions
            entries_to_lookup = [e for e in vocab_entries if e.needs_definition]
            
            # Perform batch lookup
            definitions = lookup_service.lookup_batch(entries_to_lookup)
            
            # Update vocab entries with found definitions
            successful_lookups = 0
            for entry in vocab_entries:
                if entry.needs_definition and entry.word in definitions:
                    found_def = definitions[entry.word]
                    if found_def:
                        entry.definition = found_def.definition
                        if not entry.part_of_speech:
                            entry.part_of_speech = found_def.part_of_speech
                        if not entry.example and found_def.example:
                            entry.example = found_def.example
                        successful_lookups += 1
            
            logger.info(f"\n✓ Successfully found {successful_lookups}/{entries_needing_defs} definitions")
            step_offset = 1
        elif args.skip_lookup:
            logger.info("\nSkipping definition lookup (--skip-lookup flag set)")
        
        # STEP 3: Save consolidated vocabulary markdown
        print_step(2 + step_offset, total_steps, "Generating consolidated vocabulary markdown")
        
        vocab_md_path = extractor.save_consolidated_markdown(args.output_vocab)
        logger.info(f"\n✓ Saved consolidated vocabulary to: {vocab_md_path}")
        
        # STEP 4: Generate Anki CSV
        print_step(3 + step_offset, total_steps, "Generating Anki CSV file")
        
        generator = AnkiCSVGenerator(vocab_entries)
        csv_path = generator.generate_csv(args.output_csv)
        logger.info(f"\n✓ Generated Anki CSV file: {csv_path}")
        
        # Generate missing definitions report
        missing_def_path = generator.generate_missing_definitions_report("missing_definitions.md")
        if missing_def_path:
            logger.info(f"⚠ Generated missing definitions report: {missing_def_path}")
        
        # STEP 5: Print summary and instructions
        print_step(4 + step_offset, total_steps, "Summary and Next Steps")
        
        # Build file list
        files_generated = [
            f"  1. {vocab_md_path} - Consolidated vocabulary in markdown format",
            f"  2. {csv_path} - Anki-ready flashcard CSV file"
        ]
        if missing_def_path:
            files_generated.append(f"  3. {missing_def_path} - Words missing definitions (NEEDS ATTENTION)")
        
        logger.info(f"""
FILES GENERATED:
{chr(10).join(files_generated)}

STATISTICS:
  • Total vocabulary entries extracted: {len(vocab_entries)}
  • Entries with definitions: {sum(1 for e in vocab_entries if e.definition)}
  • Flashcards created: {sum(1 for e in vocab_entries if e.definition)}
  • Words missing definitions: {sum(1 for e in vocab_entries if not e.definition)}
  • Books processed: {len(set(e.book_title for e in vocab_entries))}

NEXT STEPS:
  1. Review the consolidated vocabulary in '{vocab_md_path}'
  2. {'⚠ CHECK ' + str(missing_def_path) + ' for words needing definitions' if missing_def_path else 'All words have definitions!'}
  3. {'Add missing definitions and re-run, or' if missing_def_path else 'Edit any definitions that need manual correction'}
  4. Import '{csv_path}' into Anki (see instructions below)
""")
        
        logger.info(generator.generate_import_instructions())
        
        logger.info("\n" + "="*70)
        logger.info("✓ PROCESSING COMPLETE!")
        logger.info("="*70 + "\n")
        
        return 0
        
    except ValueError as e:
        logger.error(f"\nError: {e}")
        return 1
    except KeyboardInterrupt:
        logger.error("\n\nOperation cancelled by user.")
        return 1
    except Exception as e:
        logger.error(f"\nUnexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
