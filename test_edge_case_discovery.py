#!/usr/bin/env python3
"""
Edge Case Discovery Agent
Analyzes the codebase and identifies potential edge cases for testing.

This agent systematically examines the vocabulary extraction system
and generates a comprehensive list of edge cases that need testing.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class EdgeCase:
    """Represents a discovered edge case for testing"""
    category: str
    name: str
    description: str
    test_data: str
    expected_behavior: str
    priority: str  # high, medium, low


class EdgeCaseDiscoveryAgent:
    """
    Intelligent agent that discovers edge cases by analyzing system components.
    
    This agent uses knowledge of common failure modes in text parsing,
    API interactions, and file I/O to generate comprehensive test scenarios.
    """
    
    def __init__(self):
        self.edge_cases = []
    
    def discover_all_edge_cases(self) -> List[EdgeCase]:
        """
        Main discovery method that orchestrates all edge case identification.
        
        Returns:
            List of all discovered edge cases
        """
        print("\n" + "="*70)
        print("EDGE CASE DISCOVERY AGENT - Starting Analysis")
        print("="*70 + "\n")
        
        # Discover edge cases by category
        self._discover_file_parsing_cases()
        self._discover_vocab_extraction_cases()
        self._discover_definition_lookup_cases()
        self._discover_csv_generation_cases()
        self._discover_system_integration_cases()
        
        # Report findings
        self._report_findings()
        
        return self.edge_cases
    
    def _discover_file_parsing_cases(self):
        """Discover edge cases related to file parsing"""
        print("🔍 Analyzing: File Parsing Edge Cases...")
        
        cases = [
            EdgeCase(
                category="File Parsing",
                name="Empty File",
                description="Markdown file exists but is completely empty",
                test_data="",
                expected_behavior="Should return empty list without error",
                priority="high"
            ),
            EdgeCase(
                category="File Parsing",
                name="No Header",
                description="File has vocab section but no title header",
                test_data="## Vocabulary\nword, n. definition",
                expected_behavior="Should use filename as fallback title",
                priority="high"
            ),
            EdgeCase(
                category="File Parsing",
                name="Malformed Header",
                description="Title header without 'by' separator",
                test_data="# Some Random Title\n## Vocabulary\nword, n. def",
                expected_behavior="Should extract title, use 'Unknown Author'",
                priority="medium"
            ),
            EdgeCase(
                category="File Parsing",
                name="Multiple Vocab Sections",
                description="File has multiple ## Vocabulary headers",
                test_data="# Book\n## Vocabulary\nword1, n. def1\n## Vocabulary\nword2, n. def2",
                expected_behavior="Should extract only from first section",
                priority="medium"
            ),
            EdgeCase(
                category="File Parsing",
                name="Mixed Case Headers",
                description="Vocab section with mixed case: ## VoCaBuLaRy",
                test_data="# Book\n## VoCaBuLaRy\nword, n. definition",
                expected_behavior="Should handle case-insensitively",
                priority="high"
            ),
            EdgeCase(
                category="File Parsing",
                name="Unicode in Header",
                description="Title with unicode characters",
                test_data="# _Café Française_ by José García\n## Vocabulary\nword, n. def",
                expected_behavior="Should preserve unicode correctly",
                priority="high"
            ),
            EdgeCase(
                category="File Parsing",
                name="Very Long Title",
                description="Book title exceeding 200 characters",
                test_data="# " + ("A" * 250) + " by Author\n## Vocabulary\nword, n. def",
                expected_behavior="Should handle without truncation errors",
                priority="low"
            ),
        ]
        
        self.edge_cases.extend(cases)
        print(f"   Found {len(cases)} file parsing edge cases\n")
    
    def _discover_vocab_extraction_cases(self):
        """Discover edge cases related to vocabulary extraction"""
        print("🔍 Analyzing: Vocabulary Extraction Edge Cases...")
        
        cases = [
            EdgeCase(
                category="Vocab Extraction",
                name="Empty Vocab Section",
                description="## Vocabulary header with no entries below",
                test_data="# Book\n## Vocabulary\n\n## Next Section",
                expected_behavior="Should return empty list for that section",
                priority="high"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Only Whitespace Entries",
                description="Vocab section with blank lines and spaces",
                test_data="# Book\n## Vocabulary\n   \n\t\n  ",
                expected_behavior="Should skip whitespace-only lines",
                priority="medium"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Word with Multiple Commas",
                description="Entry like: word, n., v. multiple meanings",
                test_data="word, n., v. has multiple commas, in definition",
                expected_behavior="Should parse first comma as separator",
                priority="high"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Word with Apostrophe",
                description="Words like: can't, it's, Scia'new",
                test_data="can't, v. cannot",
                expected_behavior="Should preserve apostrophe in word",
                priority="high"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Multi-word Terms",
                description="Phrases like: black beauty, french tricks",
                test_data="black beauty, n. type of drug",
                expected_behavior="Should treat entire phrase as single term",
                priority="high"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Special Characters in Word",
                description="Words with hyphens, slashes, etc.",
                test_data="mother-in-law, n. relative\nand/or, conj. both",
                expected_behavior="Should preserve special characters",
                priority="medium"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Nested Italics",
                description="Example with _multiple _nested_ italics_",
                test_data="word, n. definition _example with _nested_ text_",
                expected_behavior="Should extract outermost italic as example",
                priority="low"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Missing Definition Comma",
                description="Entry without comma separator: word n. definition",
                test_data="word n. definition here",
                expected_behavior="Should handle gracefully or mark needs lookup",
                priority="medium"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Only Word No Punctuation",
                description="Just a word: bareword",
                test_data="bareword",
                expected_behavior="Should mark for definition lookup",
                priority="high"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Number in Word",
                description="Words with numbers: COVID-19, 5-star",
                test_data="COVID-19, n. disease",
                expected_behavior="Should preserve numbers in word",
                priority="medium"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Very Long Definition",
                description="Definition exceeding 500 characters",
                test_data="word, n. " + ("definition " * 100),
                expected_behavior="Should handle without truncation",
                priority="low"
            ),
            EdgeCase(
                category="Vocab Extraction",
                name="Duplicate Words",
                description="Same word appears multiple times in file",
                test_data="word, n. definition1\nword, v. definition2",
                expected_behavior="Should create separate entries for each",
                priority="medium"
            ),
        ]
        
        self.edge_cases.extend(cases)
        print(f"   Found {len(cases)} vocab extraction edge cases\n")
    
    def _discover_definition_lookup_cases(self):
        """Discover edge cases related to API definition lookup"""
        print("🔍 Analyzing: Definition Lookup Edge Cases...")
        
        cases = [
            EdgeCase(
                category="Definition Lookup",
                name="Network Timeout",
                description="API request times out",
                test_data="simulatetimeout",
                expected_behavior="Should handle gracefully, continue processing",
                priority="high"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Rate Limit Exceeded",
                description="Too many requests to API",
                test_data="multiple rapid requests",
                expected_behavior="Should respect rate limiting delays",
                priority="high"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Non-English Word",
                description="Looking up foreign language words",
                test_data="Guglhupf",
                expected_behavior="Should handle 404 gracefully",
                priority="medium"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Slang Term",
                description="Modern slang not in dictionary",
                test_data="yeet",
                expected_behavior="Should mark as not found, continue",
                priority="medium"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Proper Noun",
                description="Person or place names",
                test_data="Shakespeare",
                expected_behavior="Should handle appropriately",
                priority="low"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Multi-word Phrase",
                description="Looking up phrase instead of single word",
                test_data="kick the bucket",
                expected_behavior="Should likely return not found",
                priority="medium"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Special Characters in Lookup",
                description="Words with non-alphanumeric chars",
                test_data="mother-in-law",
                expected_behavior="Should handle or clean appropriately",
                priority="medium"
            ),
            EdgeCase(
                category="Definition Lookup",
                name="Empty String Lookup",
                description="Attempting to look up empty string",
                test_data="",
                expected_behavior="Should skip or handle gracefully",
                priority="high"
            ),
        ]
        
        self.edge_cases.extend(cases)
        print(f"   Found {len(cases)} definition lookup edge cases\n")
    
    def _discover_csv_generation_cases(self):
        """Discover edge cases related to CSV generation"""
        print("🔍 Analyzing: CSV Generation Edge Cases...")
        
        cases = [
            EdgeCase(
                category="CSV Generation",
                name="Quotes in Definition",
                description="Definition contains quotation marks",
                test_data='word, n. a "quoted" definition',
                expected_behavior="Should escape quotes properly in CSV",
                priority="high"
            ),
            EdgeCase(
                category="CSV Generation",
                name="Commas in Definition",
                description="Definition contains commas",
                test_data="word, n. definition, with, commas",
                expected_behavior="Should quote CSV field properly",
                priority="high"
            ),
            EdgeCase(
                category="CSV Generation",
                name="Newlines in Definition",
                description="Definition spans multiple lines",
                test_data="word, n. definition\nwith newlines",
                expected_behavior="Should preserve or handle in CSV",
                priority="medium"
            ),
            EdgeCase(
                category="CSV Generation",
                name="HTML in Definition",
                description="Definition already contains HTML tags",
                test_data="word, n. definition with <b>html</b>",
                expected_behavior="Should escape or preserve HTML",
                priority="medium"
            ),
            EdgeCase(
                category="CSV Generation",
                name="Empty Example Field",
                description="Entry with no example usage",
                test_data="word, n. definition",
                expected_behavior="Should not include empty example section",
                priority="low"
            ),
            EdgeCase(
                category="CSV Generation",
                name="Very Long Tag List",
                description="Entry generates many tags",
                test_data="long author and book names",
                expected_behavior="Should handle all tags in CSV",
                priority="low"
            ),
            EdgeCase(
                category="CSV Generation",
                name="Unicode in CSV",
                description="Unicode characters in word or definition",
                test_data="café, n. coffee shop",
                expected_behavior="Should write UTF-8 encoded CSV",
                priority="high"
            ),
        ]
        
        self.edge_cases.extend(cases)
        print(f"   Found {len(cases)} CSV generation edge cases\n")
    
    def _discover_system_integration_cases(self):
        """Discover edge cases for overall system integration"""
        print("🔍 Analyzing: System Integration Edge Cases...")
        
        cases = [
            EdgeCase(
                category="System Integration",
                name="No Markdown Files",
                description="Directory with no .md files",
                test_data="empty directory",
                expected_behavior="Should report 0 files found, exit gracefully",
                priority="high"
            ),
            EdgeCase(
                category="System Integration",
                name="Permission Denied",
                description="Cannot read markdown file due to permissions",
                test_data="file with no read permission",
                expected_behavior="Should log error, continue with other files",
                priority="medium"
            ),
            EdgeCase(
                category="System Integration",
                name="Recursive Subdirectories",
                description="Markdown files in nested subdirectories",
                test_data="dir/subdir/file.md",
                expected_behavior="Should find all files recursively",
                priority="high"
            ),
            EdgeCase(
                category="System Integration",
                name="Symlinks",
                description="Directory contains symbolic links",
                test_data="symlink to file.md",
                expected_behavior="Should follow or skip appropriately",
                priority="low"
            ),
            EdgeCase(
                category="System Integration",
                name="Binary File Named .md",
                description="Non-text file with .md extension",
                test_data="image.md (binary data)",
                expected_behavior="Should handle decode errors gracefully",
                priority="medium"
            ),
            EdgeCase(
                category="System Integration",
                name="Concurrent Execution",
                description="Running multiple instances simultaneously",
                test_data="two processes on same directory",
                expected_behavior="Should handle without file conflicts",
                priority="low"
            ),
            EdgeCase(
                category="System Integration",
                name="Disk Space Full",
                description="Cannot write output files due to disk space",
                test_data="full disk",
                expected_behavior="Should raise clear error message",
                priority="medium"
            ),
            EdgeCase(
                category="System Integration",
                name="Large Directory",
                description="Processing 1000+ markdown files",
                test_data="directory with many files",
                expected_behavior="Should handle efficiently without memory issues",
                priority="medium"
            ),
        ]
        
        self.edge_cases.extend(cases)
        print(f"   Found {len(cases)} system integration edge cases\n")
    
    def _report_findings(self):
        """Generate a comprehensive report of discovered edge cases"""
        print("="*70)
        print("EDGE CASE DISCOVERY COMPLETE")
        print("="*70 + "\n")
        
        # Count by category
        by_category = {}
        for case in self.edge_cases:
            if case.category not in by_category:
                by_category[case.category] = []
            by_category[case.category].append(case)
        
        print("Summary by Category:")
        for category, cases in sorted(by_category.items()):
            print(f"  • {category}: {len(cases)} edge cases")
        
        print(f"\nTotal Edge Cases Discovered: {len(self.edge_cases)}")
        
        # Count by priority
        high_priority = sum(1 for c in self.edge_cases if c.priority == "high")
        medium_priority = sum(1 for c in self.edge_cases if c.priority == "medium")
        low_priority = sum(1 for c in self.edge_cases if c.priority == "low")
        
        print(f"\nPriority Breakdown:")
        print(f"  • High Priority:   {high_priority}")
        print(f"  • Medium Priority: {medium_priority}")
        print(f"  • Low Priority:    {low_priority}")
        
        print("\n" + "="*70 + "\n")
    
    def export_test_plan(self, filename: str = "test_plan.md"):
        """
        Export discovered edge cases as a markdown test plan
        
        Args:
            filename: Output filename for test plan
        """
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("# Test Plan - Edge Cases\n\n")
            f.write(f"**Generated by Edge Case Discovery Agent**\n\n")
            f.write(f"Total edge cases identified: {len(self.edge_cases)}\n\n")
            
            # Group by category
            by_category = {}
            for case in self.edge_cases:
                if case.category not in by_category:
                    by_category[case.category] = []
                by_category[case.category].append(case)
            
            for category in sorted(by_category.keys()):
                f.write(f"\n## {category}\n\n")
                
                for case in by_category[category]:
                    f.write(f"### {case.name} [{case.priority.upper()}]\n\n")
                    f.write(f"**Description:** {case.description}\n\n")
                    f.write(f"**Test Data:**\n```\n{case.test_data}\n```\n\n")
                    f.write(f"**Expected Behavior:** {case.expected_behavior}\n\n")
                    f.write("---\n\n")
        
        print(f"✓ Test plan exported to: {filename}")


def main():
    """Main execution function"""
    agent = EdgeCaseDiscoveryAgent()
    edge_cases = agent.discover_all_edge_cases()
    
    # Export test plan
    agent.export_test_plan()
    
    print(f"\n✓ Discovery agent has identified {len(edge_cases)} edge cases")
    print("  These will be used by the test execution agent.\n")


if __name__ == "__main__":
    main()
