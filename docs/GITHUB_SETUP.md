# GitHub Setup Guide

> **✅ SETUP COMPLETE** - This was the original setup guide for the repository.
> All issues have been created, labels configured, and workflows deployed.
> This file is kept for historical reference and project planning documentation.
> 
> View the issues at: https://github.com/RichardLitt/markdown-to-anki/issues

## Creating the Repository

###1. Create Private Repository on GitHub

1. Go to https://github.com/new
2. Repository settings:
   - **Owner**: richard
   - **Repository name**: `markdown-to-anki`
   - **Description**: "Extract vocabulary from markdown book reviews and generate Anki flashcards"
   - **Visibility**: ✓ Private
   - **Initialize**: Do NOT initialize with README (we have one)

3. Click "Create repository"

### 2. Connect Local Repository

```bash
cd /Users/richard/src/markdown-to-anki

# Initialize git if not already done
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Vocabulary extraction system v1.1.0

- Modular Python system for extracting vocabulary
- Automatic definition lookup via dictionary API
- Anki CSV generation with HTML formatting
- Comprehensive documentation and type hints
- Professional logging and error handling
- MIT License"

# Add remote
git remote add origin git@github.com:richard/markdown-to-anki.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### 3. Repository Configuration

After pushing, configure the repository:

1. **Topics** (Settings → General):
   - `anki`
   - `vocabulary`
   - `markdown`
   - `flashcards`
   - `python`
   - `education`

2. **About** section:
   - Description: "Extract vocabulary from markdown book reviews and generate Anki flashcards"
   - Website: (optional)
   - ✓ Releases
   - ✓ Packages

## Suggested GitHub Issues

Below are comprehensive issues to open for future development. Create these under the "Issues" tab.

---

### Issue #1: Add comprehensive test suite
**Labels**: `enhancement`, `testing`, `high-priority`

**Description:**
Currently, the project has an edge case discovery agent but no actual test execution. Need a comprehensive test suite with:

- [ ] Unit tests for vocab_extractor.py
- [ ] Unit tests for definition_lookup.py
- [ ] Unit tests for csv_generator.py
- [ ] Integration tests for the full pipeline
- [ ] Test execution agent that uses edge cases from discovery agent
- [ ] CI/CD integration (GitHub Actions)
- [ ] Code coverage reporting

**Acceptance Criteria:**
- All modules have >80% test coverage
- Tests run automatically on push
- Test execution agent validates all discovered edge cases

---

### Issue #2: Support additional dictionary sources
**Labels**: `enhancement`, `feature`

**Description:**
Currently only uses Free Dictionary API. Add support for multiple dictionary sources:

- [ ] Merriam-Webster API
- [ ] Oxford Dictionaries API
- [ ] Wiktionary (scraping or API)
- [ ] Fallback chain (try multiple sources)
- [ ] Configuration for preferred dictionary source
- [ ] Handle API authentication/keys

**Acceptance Criteria:**
- Can configure which dictionary to use
- Automatic fallback if primary source fails  
- API keys managed via environment variables

---

### Issue #3: Add audio pronunciation support
**Labels**: `enhancement`, `feature`, `anki`

**Description:**
Enhance flashcards with audio pronunciation:

- [ ] Download pronunciation audio from dictionary API
- [ ] Store audio files locally
- [ ] Reference audio in Anki CSV
- [ ] Support for multiple pronunciation variants (US/UK)
- [ ] Option to include/exclude audio

**Acceptance Criteria:**
- Audio files downloaded and organized
- Anki cards include pronunciation
- Configurable via command-line flag

---

### Issue #4: Web interface for vocabulary management
**Labels**: `enhancement`, `feature`, `ui`

**Description:**
Create a web interface for easier vocabulary management:

- [ ] Flask or FastAPI backend
- [ ] Upload markdown files via web
- [ ] Edit vocabulary entries before export
- [ ] Preview flashcards
- [ ] Download CSV directly
- [ ] Batch processing interface

**Acceptance Criteria:**
- Functional web UI
- All CLI features available in web interface
- Responsive design

---

### Issue #5: Improve vocabulary parsing accuracy
**Labels**: `enhancement`, `parsing`, `high-priority`

**Description:**
Current parsing has limitations. Improvements needed:

- [ ] Handle multi-line definitions
- [ ] Support for etymologies
- [ ] Parse pronunciation guide syntax
- [ ] Handle nested formatting (bold in italic, etc.)
- [ ] Support for alternative definitions (1., 2., etc.)
- [ ] Handle abbreviations better

**Acceptance Criteria:**
- Parser handles complex formatting
- Few or no parse failures on varied input
- Comprehensive test cases

---

### Issue #6: Add duplicate detection and merging
**Labels**: `enhancement`, `feature`

**Description:**
Handle duplicate vocabulary entries intelligently:

- [ ] Detect exact word duplicates across files
- [ ] Detect similar words (fuzzy matching)
- [ ] Option to merge duplicate definitions
- [ ] Warn about conflicts (different definitions)
- [ ] Configurable duplicate handling strategy

**Acceptance Criteria:**
- Duplicates identified accurately
- User can choose merge strategy
- No data loss during merging

---

### Issue #7: Export to additional formats
**Labels**: `enhancement`, `feature`

**Description:**
Support export beyond just Anki CSV:

- [ ] JSON export for programmatic use
- [ ] Plain text flashcards
- [ ] Quizlet import format
- [ ] HTML study page
- [ ] PDF vocabulary list
- [ ] Excel/Googlesheets format

**Acceptance Criteria:**
- Multiple export formats available
- Format selection via command-line flag
- All formats maintain full data

---

### Issue #8: Add word frequency analysis
**Labels**: `enhancement`, `analytics`

**Description:**
Provide insights about extracted vocabulary:

- [ ] Word frequency across all books
- [ ] Most common authors' vocabulary
- [ ] Reading level analysis
- [ ] POS distribution statistics
- [ ] Visualization of vocabulary trends
- [ ] CSV/JSON export of statistics

**Acceptance Criteria:**
- Detailed statistics generated
- Optional visualization output
- Export statistics separately

---

### Issue #9: Support for non-English languages
**Labels**: `enhancement`, `feature`, `i18n`

**Description:**
Extend system to handle multiple languages:

- [ ] Language detection
- [ ] Multi-language dictionary APIs
- [ ] Unicode handling verification
- [ ] RTL language support  
- [ ] Language-specific POS tagging
- [ ] Configurable target language

**Acceptance Criteria:**
- Works with at least 3 languages (EN, ES, FR)
- Automatic language detection
- Proper Unicode handling

---

### Issue #10: Performance optimization for large datasets
**Labels**: `enhancement`, `performance`

**Description:**
Optimize for processing large vocabulary collections:

- [ ] Parallel file processing
- [ ] Database backend for large collections
- [ ] Incremental processing (only new files)
- [ ] Progress bars for long operations
- [ ] Memory usage optimization
- [ ] Benchmark suite

**Acceptance Criteria:**
- Can process 1000+ files efficiently
- <50% memory usage for large datasets
- Benchmarks show improvement

---

### Issue #11: Add interactive vocabulary review mode
**Labels**: `enhancement`, `feature`

**Description:**
Before generating Anki cards, review and edit:

- [ ] Interactive CLI for reviewing entries
- [ ] Edit definitions before export
- [ ] Mark entries to exclude
- [ ] Add notes or tags
- [ ] Save review state for later
- [ ] Undo/redo support

**Acceptance Criteria:**
- User can review all entries interactively
- Changes persist to export
- Good UX with keyboard shortcuts

---

### Issue #12: Documentation improvements
**Labels**: `documentation`, `high-priority`

**Description:**
Enhance project documentation:

- [ ] API documentation (Sphinx or similar)
- [ ] Developer guide for contributors
- [ ] Architecture diagram
- [ ] Video tutorial
- [ ] Example workflows
- [ ] FAQ section
- [ ] Troubleshooting guide

**Acceptance Criteria:**
- Comprehensive API docs generated
- New contributors can onboard easily
- Common issues documented

---

## Issue Priority Matrix

### High Priority
1. #1 - Add comprehensive test suite
2. #5 - Improve vocabulary parsing accuracy  
3. #12 - Documentation improvements

### Medium Priority
4. #2 - Support additional dictionary sources
5. #6 - Add duplicate detection
6. #10 - Performance optimization

### Low Priority  
7. #3 - Audio pronunciation support
8. #4 - Web interface
9. #7 - Additional export formats
10. #8 - Word frequency analysis
11. #9 - Multi-language support
12. #11 - Interactive review mode

## Milestones

### Milestone 1: Testing & Stability (v1.2.0)
- Issue #1
- Issue #5
- Issue #12

### Milestone 2: Enhanced Features (v1.3.0)
- Issue #2
- Issue #6
- Issue #7

### Milestone 3: Advanced Capabilities (v2.0.0)
- Issue #3
- Issue #4
- Issue #8
- Issue #9
- Issue #10
- Issue #11

## Labels to Create

Create these labels in your repository:

- `enhancement` - New features or improvements
- `bug` - Something isn't working
- `documentation` - Documentation improvements
- `testing` - Related to test suite
- `high-priority` - Critical issues
- `feature` - New functionality
- `performance` - Speed/efficiency improvements
- `ui` - User interface related
- `parsing` - Vocabulary parsing logic
- `anki` - Anki-specific features
- `analytics` - Data analysis features
- `i18n` - Internationalization

## GitHub Actions Workflow

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.10', '3.11', '3.12']
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    - name: Run tests
      run: |
        pytest --cov=. --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

This sets up automatic testing on every push!
