# Sample Book Reviews

This folder contains sample markdown book review files for testing the vocabulary extraction system.

## Files

- **Bennett-The-Uncommon-Reader.md** - Review of "The Uncommon Reader" by Alan Bennett
- **Bradley-Hawkmistress.md** - Review of "Hawkmistress!" by Marion Zimmer Bradley
- **Moore-Bird-Magic.md** - Review of "Bird Magic" by Barbara Moore
- **National-Geographic-1960-08.md** - Review of August 1960 National Geographic
- **Reid-A-Crowbar-in-the-Buddhist-Garden.md** - Review of "A Crowbar in the Buddhist Garden" by Stephen Reid

## Usage

These files demonstrate the expected format for markdown book reviews with vocabulary sections. Use them to test the extraction system:

```bash
python main.py sample_books/
```

## Format

Each review file follows this structure:

```markdown
# _Book Title_ by Author Name

## Review
Your review text here...

## Vocabulary
word, part_of_speech. definition _example usage_
another_word, n. definition
```
