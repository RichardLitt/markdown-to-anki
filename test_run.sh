#!/bin/bash
# Quick test script to run the vocabulary extractor on sample files

echo "Running Markdown to Anki Vocabulary Converter..."
echo

# Run the main script on sample_books directory
python main.py sample_books/

echo
echo "Validating output..."
echo

# Validate the generated CSV
python validate_output.py anki_vocab.csv

echo
echo "✅ Test complete! Check the generated files:"
echo "  - sample_books/consolidated_vocab.md"
echo "  - anki_vocab.csv"
echo
