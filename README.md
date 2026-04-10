# Markdown to Anki Vocabulary Converter

A modular Python toolkit that extracts vocabulary from markdown book review files and generates Anki-ready flashcards with automatic definition lookup.

## Features

- **Recursive Directory Scanning**: Automatically finds all markdown files in a directory and its subdirectories
- **Smart Vocabulary Extraction**: Parses various vocabulary entry formats
- **Automatic Definition Lookup**: Uses the Free Dictionary API to fetch definitions for words without them
- **Persistent Cache**: Saves API lookups to avoid re-querying the same words across multiple runs
- **Missing Definitions Report**: Generates a report highlighting words that need definitions, making it easy to add them later
- **Book Context Preservation**: Each flashcard includes the book title and author for better recall
- **Consolidated Markdown Output**: Creates a single markdown file with all extracted vocabulary
- **Anki CSV Generation**: Produces an importable CSV file with HTML-formatted flashcards
- **Intelligent Tagging**: Organizes cards by author, book, and part of speech

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Directory Structure

```
markdown-to-anki/
├── main.py                 # Main orchestrator script
├── vocab_extractor.py      # Vocabulary extraction module
├── definition_lookup.py    # Dictionary API lookup module
├── csv_generator.py        # Anki CSV generation module
├── validate_output.py      # Output validation utility
├── test_edge_case_discovery.py  # Test suite
├── test_run.sh            # Quick test script
├── requirements.txt        # Python dependencies
├── sample_books/          # Sample markdown book reviews for testing
├── docs/                  # Documentation
│   ├── CHANGELOG.md       # Version history
│   ├── CODE_IMPROVEMENTS.md
│   ├── COMPLETION_SUMMARY.md
│   ├── GITHUB_SETUP.md
│   └── PROJECT_SUMMARY.md
├── LICENSE                # MIT License
└── README.md             # This file
```

## Usage

### Basic Usage

Process the included sample books:

```bash
python main.py sample_books/
```

Process all markdown files in the current directory:

```bash
python main.py .
```

### Process a Specific Directory

```bash
python main.py /path/to/your/book/reviews
```

### Advanced Options

```bash
# Skip automatic definition lookup
python main.py --skip-lookup

# Customize output filenames
python main.py --output-vocab my_vocab.md --output-csv my_anki.csv

# Adjust API rate limiting (seconds between requests)
python main.py --rate-limit 1.0

# View all options
python main.py --help
```

## Markdown File Format

Your markdown book review files should follow this structure:

```markdown
# _Book Title_ by Author Name

## Review
Your review text here...

## Vocabulary
word, part_of_speech. definition _example usage_
another_word, n. definition
word_without_definition
```

The script recognizes both `## Vocabulary` and `## Vocab` section headers.

### Supported Vocabulary Entry Formats

1. **Full entry with comma**: `word, pos. definition _example_`
2. **Without example**: `word, pos. definition`
3. **Without POS**: `word, definition`
4. **With parentheses**: `word (pos.): definition` or `word (pos.) - definition`
5. **With dash separator**: `word - definition`
6. **Word only**: `word` (definition will be looked up automatically)
7. **With language tag**: `word (lang, pos.): definition` or `word (lang):` 
   - Use ISO 639-1 codes: `de` (German), `fr` (French), `es` (Spanish), etc.
   - Examples:
     - `Haus (de, n.): house`
     - `café (fr): coffee shop`
     - `Guglhupf (de)` (will look up in German dictionary)

**Language Tag Features:**
- Adds `lang::code` tags to flashcards for easy filtering in Anki
- Automatically queries the correct language dictionary API when looking up definitions
- Only use language tags when you explicitly know the word is from another language

**Automatic Filtering:**
The parser automatically filters out:
- Comment lines (starting with "Didn't", "No", "A few", "Note:", etc.)
- Lines with markdown formatting issues (unmatched quotes, bullet points with bold)
- Lines that look like sentences rather than vocabulary entries

### Recommended Entry Format

**For best parsing results, use these one-line formats:**

**English words:**
```
word, n. definition
word (n.): definition
word - definition
```

**Non-English words** (use ISO 639-1 language codes: `de`, `fr`, `es`, `it`, `pt`, etc.):
```
Schadenfreude (de, n.): pleasure from others' misfortune
croissant (fr): crescent-shaped pastry
```

#### Common Language Codes

Based on your vocabulary collection, here are the ISO 639-1/3 codes for languages you use:

| Language   | ISO Code | Count | Example |
|------------|----------|-------|---------|
| French     | `fr`     | 34    | `café (fr): coffee` |
| Scottish Gaelic | `gd` | 24    | `whisky (gd): water of life` |
| Latin      | `la`     | 24    | `habeas corpus (la): you have the body` |
| Scots      | `sco`    | 15    | `braw (sco): fine, good` |
| Irish Gaelic | `ga`   | 9     | `colleen (ga): girl` |
| Middle English | `enm` | 8     | `nightingale (enm): night singer` |
| Greek      | `el`     | 8     | `agora (el): marketplace` |
| Spanish    | `es`     | 6     | `bodega (es): wine cellar` |
| German     | `de`     | 6     | `Zeitgeist (de): spirit of the age` |
| Russian    | `ru`     | 5     | `blat (ru): informal connections` |
| Portuguese | `pt`     | 5     | `saudade (pt): melancholic longing` |
| Japanese   | `ja`     | 4     | `tsunami (ja): harbor wave` |
| Italian    | `it`     | 4     | `dolce vita (it): sweet life` |
| Yiddish    | `yi`     | 3     | `chutzpah (yi): audacity` |
| Old English | `ang`   | 3     | `wyrd (ang): fate` |
| Old Norse  | `non`    | 2     | `berserk (non): bear shirt` |
| Dutch      | `nl`     | 2     | `booze (nl): to drink heavily` |
| Chinese    | `zh`     | 2     | `feng shui (zh): wind-water` |
| Arabic     | `ar`     | 2     | `wadi (ar): dry riverbed` |
| Urdu       | `ur`     | 1     | `lascar (ur): soldier` |
| Swedish    | `sv`     | 1     | `smorgasbord (sv): buffet` |
| Polish     | `pl`     | 1     | `kielbasa (pl): sausage` |
| Persian    | `fa`     | 1     | `bazaar (fa): market` |
| Norwegian  | `no`     | 1     | `slalom (no): sloping track` |
| Hebrew     | `he`     | 1     | `shibboleth (he): test phrase` |
| Czech      | `cs`     | 1     | `robot (cs): forced labor` |
| Basque     | `eu`     | 1     | `bizarre (eu): beard` |

**Note:** For ancient/historical languages like Greek and Latin, modern ISO codes are used. Use `grc` for Ancient Greek or `la` for Latin if you need to distinguish classical forms.

**Tips for clean parsing:**
- **One line per entry** - avoid multi-line definitions
- **Use standard POS tags**: `n`, `v`, `adj`, `adv`, `noun`, `verb`, `adjective`, `adverb`
- **Avoid parentheses for descriptions** - `schav (sorrel), soup` should be `schav, sorrel soup`
- **Keep definitions concise** - save long etymologies or quotes for notes elsewhere
- **Use dashes for simple entries** - `word - definition` when no POS is needed
- **Language tags require separators** - Use `(de):` or `(de, n.):`, not just `(de)`

## Output Files

The script generates these files:

1. **consolidated_vocab.md**: A markdown file with all vocabulary grouped by book
2. **anki_vocab.csv**: An Anki-ready CSV file for import
3. **missing_definitions.md**: A report of words without definitions (only generated if there are words missing definitions)

### Missing Definitions Report

When the script encounters words without definitions (either because they weren't found in the dictionary API or weren't included in your source files), it generates a `missing_definitions.md` report that:

- Lists all words that need definitions
- Groups them by source book for easy reference
- Includes example usage when available
- Provides instructions for adding definitions

This makes it easy to go back and add definitions to your source files, then re-run the converter.

### Persistent Definition Cache

The script automatically saves all dictionary API lookups to `definition_cache.json`. This means:

- **Faster subsequent runs**: Words already looked up won't hit the API again
- **Respects API limits**: Avoids unnecessary requests to the Free Dictionary API
- **Works across sessions**: The cache persists between runs, even weeks or months later
- **Includes failures**: Even words not found in the dictionary are cached, so you won't waste time re-checking them

The cache file is automatically managed - you don't need to do anything. If you ever want to force a fresh lookup of a word, simply delete or edit the `definition_cache.json` file.

## Importing into Anki

1. Open Anki
2. Go to **File → Import**
3. Select the generated `anki_vocab.csv` file
4. Configure import settings:
   - **Type**: Basic (and reversed card)
   - **Fields separated by**: Comma
   - **Allow HTML in fields**: ✓ YES (important!)
   - Field mapping:
     - Field 1 → Front
     - Field 2 → Back
     - Field 3 → Tags
5. Click **Import**

## Flashcard Format

**Front of Card:**
- Word in bold
- Part of speech in italics (if available)

**Back of Card:**
- Definition
- Example usage (if available)
- Book title and author
- "(Automatically imported)" tag for looked-up definitions

**Tags:**
- `vocabulary` - all cards
- `author::AuthorName` - organized by author
- `book::BookTitle` - organized by book
- `pos::noun` - organized by part of speech
- `lang::de` - non-English words (e.g., German, French, Spanish)
- `auto_imported` - definitions fetched automatically

## Module Architecture

The system is organized as a modular pipeline with specialized components:

1. **vocab_extractor.py**: Scans markdown files and extracts vocabulary entries
2. **definition_lookup.py**: Looks up missing definitions using online dictionary API
3. **csv_generator.py**: Generates Anki-compatible CSV files
4. **main.py**: Orchestrates the entire workflow

Each module can be used independently for testing or custom workflows.

## Testing Individual Modules

### Test Vocabulary Extraction
```bash
python vocab_extractor.py /path/to/directory
```

### Test Definition Lookup
```bash
python definition_lookup.py word1 word2 word3
```

### Test CSV Generation
```bash
python csv_generator.py
```

## Example Workflow

```bash
# 1. Extract vocabulary from your book reviews
python main.py ~/Documents/BookReviews

# 2. Review the consolidated vocabulary
open consolidated_vocab.md

# 3. Import into Anki
# File → Import → anki_vocab.csv

# 4. Start studying!
```

## API Usage

This tool uses the [Free Dictionary API](https://dictionaryapi.dev/) which:
- Requires no API key
- Is free to use
- Has reasonable rate limits

The script includes built-in rate limiting (0.5 seconds between requests by default) to be respectful of the API.

## Troubleshooting

**No vocabulary entries found:**
- Ensure your markdown files have `## Vocabulary` or `## Vocab` sections
- Check that vocabulary entries follow one of the supported formats

**Definition lookup fails:**
- Check your internet connection
- Try increasing the rate limit with `--rate-limit 1.0`
- Use `--skip-lookup` to skip automatic lookups

**Import issues in Anki:**
- Make sure "Allow HTML in fields" is checked
- Verify the Field mapping is correct
- Check that you're using a Basic note type

## Future Enhancements

Potential improvements:
- Support for multiple dictionary sources
- Audio pronunciation downloads
- Image integration
- Frequency analysis
- Duplicate detection
- Custom Anki note types

## License

Free to use and modify as needed.

## Author

Created for efficient vocabulary extraction from markdown book reviews.
