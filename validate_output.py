#!/usr/bin/env python3
"""
Validation and inspection script for generated vocabulary files.
"""

import csv
import sys
from pathlib import Path


def validate_csv(csv_file: str = "anki_vocab.csv"):
    """Validate the Anki CSV file format"""
    
    print(f"\n{'='*70}")
    print(f"VALIDATING: {csv_file}")
    print('='*70 + "\n")
    
    csv_path = Path(csv_file)
    
    if not csv_path.exists():
        print(f"❌ Error: File '{csv_file}' not found!")
        return False
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        if not rows:
            print("❌ Error: CSV file is empty!")
            return False
        
        print(f"✓ Total rows: {len(rows)}")
        
        # Check each row has 3 fields
        valid_rows = 0
        for i, row in enumerate(rows, 1):
            if len(row) != 3:
                print(f"❌ Row {i}: Expected 3 fields, found {len(row)}")
            else:
                valid_rows += 1
        
        print(f"✓ Valid rows: {valid_rows}/{len(rows)}")
        
        # Show sample cards
        print(f"\n{'='*70}")
        print("SAMPLE CARDS (First 3):")
        print('='*70 + "\n")
        
        for i, row in enumerate(rows[:3], 1):
            if len(row) >= 3:
                print(f"Card {i}:")
                print(f"  Front: {row[0][:80]}...")
                print(f"  Back:  {row[1][:80]}...")
                print(f"  Tags:  {row[2]}")
                print()
        
        print("✓ CSV validation complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return False


def show_statistics(csv_file: str = "anki_vocab.csv"):
    """Show statistics about the vocabulary"""
    
    print(f"\n{'='*70}")
    print("VOCABULARY STATISTICS:")
    print('='*70 + "\n")
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        # Extract tags and analyze
        all_tags = []
        authors = set()
        books = set()
        pos_tags = set()
        auto_imported = 0
        
        for row in rows:
            if len(row) >= 3:
                tags = row[2].split()
                all_tags.extend(tags)
                
                # Parse tags
                for tag in tags:
                    if tag.startswith('author::'):
                        authors.add(tag.split('::')[1])
                    elif tag.startswith('book::'):
                        books.add(tag.split('::')[1])
                    elif tag.startswith('pos::'):
                        pos_tags.add(tag.split('::')[1])
                    elif tag == 'auto_imported':
                        auto_imported += 1
        
        print(f"Total cards: {len(rows)}")
        print(f"Unique authors: {len(authors)}")
        print(f"Unique books: {len(books)}")
        print(f"Auto-imported definitions: {auto_imported}")
        print(f"\nParts of speech found: {', '.join(sorted(pos_tags))}")
        print(f"\nAuthors:")
        for author in sorted(authors):
            author_count = sum(1 for t in all_tags if t == f'author::{author}')
            print(f"  - {author.replace('_', ' ')}: {author_count} words")
        
        print(f"\nBooks:")
        for book in sorted(books):
            book_count = sum(1 for t in all_tags if t == f'book::{book}')
            print(f"  - {book.replace('_', ' ')[:40]}: {book_count} words")
        
    except Exception as e:
        print(f"Error: {e}")


def main():
    """Main function"""
    
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "anki_vocab.csv"
    
    print("\n" + "╔" + "═"*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  ANKI CSV VALIDATOR & INSPECTOR".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "═"*68 + "╝")
    
    is_valid = validate_csv(csv_file)
    
    if is_valid:
        show_statistics(csv_file)
        
        print(f"\n{'='*70}")
        print("✓ VALIDATION SUCCESSFUL!")
        print(f"  File '{csv_file}' is ready to import into Anki")
        print('='*70 + "\n")
    else:
        print(f"\n{'='*70}")
        print("❌ VALIDATION FAILED!")
        print(f"  Please check the errors above")
        print('='*70 + "\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
