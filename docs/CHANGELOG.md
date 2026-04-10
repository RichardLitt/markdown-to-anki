# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-04-09

### Added
- MIT License
- Comprehensive type hints throughout all modules
- Proper logging system replacing print statements
- Extensive docstrings following Python best practices
- Input validation and error handling
- `--verbose` flag for debug output
- Edge case discovery testing framework
- `sample_books/` directory with example book reviews
- Constants for magic numbers
- Helper methods for code organization

### Changed
- **BREAKING**: Directory must now be specified (e.g., `python main.py sample_books/`)
- Moved sample book reviews to `sample_books/` folder
- Refactored all modules for better code organization
- Improved error messages with proper logging levels
- Enhanced CSV sanitization logic for tags
- Better separation of concerns across modules
- Updated test scripts to use `sample_books/` directory

### Improved
- Code follows PEP 8 and Python best practices
- Better exception handling with specific error types
- More descriptive variable and function names
- Cleaner module imports and organization
- Professional documentation structure

### Fixed
- Removed misleading "agent swarm" terminology from documentation
- Fixed potential encoding issues with UTF-8 specification
- Improved regex patterns for vocabulary parsing
- Better handling of edge cases in title extraction

## [1.0.0] - 2026-04-09

### Added
- Initial release
- Vocabulary extraction from markdown files
- Automatic definition lookup via Free Dictionary API
- Anki CSV generation with HTML formatting
- Consolidated markdown output
- Multiple vocabulary format support
- Intelligent tagging system
- Rate limiting for API requests
- Caching for definition lookups
- Comprehensive README and documentation

[1.1.0]: https://github.com/richard/markdown-to-anki/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/richard/markdown-to-anki/releases/tag/v1.0.0
