"""
Definition Lookup Module

This module provides functionality for looking up word definitions using
the Free Dictionary API. It includes rate limiting, caching, and error handling.

Classes:
    Definition: Data class representing a word definition
    DefinitionLookup: Main class for looking up definitions

Example:
    >>> lookup = DefinitionLookup()
    >>> definition = lookup.lookup_word("example")
    >>> if definition:
    ...     print(f"{definition.word}: {definition.definition}")
"""

import requests
import time
import logging
import json
from pathlib import Path
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, asdict

# Configure logging
logger = logging.getLogger(__name__)

# Constants
DEFAULT_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
DEFAULT_RATE_LIMIT = 0.5  # seconds
REQUEST_TIMEOUT = 10  # seconds
DEFAULT_CACHE_FILE = "definition_cache.json"


@dataclass
class Definition:
    """
    Represents a word definition retrieved from a dictionary source.
    
    Attributes:
        word: The word being defined
        part_of_speech: Grammatical category (noun, verb, etc.) or None
        definition: The definition text
        example: Example usage sentence or None
        source: Name of the dictionary source
    """
    word: str
    part_of_speech: Optional[str]
    definition: str
    example: Optional[str]
    source: str = "Free Dictionary API"


class DefinitionLookup:
    """
    Looks up word definitions using the Free Dictionary API.
    
    Features:
    - Automatic rate limiting to respect API limits
    - In-memory and persistent file caching to avoid redundant requests
    - Comprehensive error handling
    
    Attributes:
        rate_limit_delay: Seconds to wait between API calls
        cache: Dictionary mapping words to their Definition objects
        cache_file: Path to the persistent cache file
        
    Example:
        >>> lookup = DefinitionLookup(rate_limit_delay=0.5)
        >>> definition = lookup.lookup_word("example")
        >>> if definition:
        ...     print(definition.definition)
    """
    
    def __init__(self, rate_limit_delay: float = DEFAULT_RATE_LIMIT, 
                 cache_file: Optional[str] = DEFAULT_CACHE_FILE) -> None:
        """
        Initialize the definition lookup service.
        
        Args:
            rate_limit_delay: Delay in seconds between API requests (default: 0.5)
            cache_file: Path to persistent cache file (default: definition_cache.json)
                       Set to None to disable persistent caching
            
        Raises:
            ValueError: If rate_limit_delay is negative
        """
        if rate_limit_delay < 0:
            raise ValueError("rate_limit_delay must be non-negative")
        self.rate_limit_delay = rate_limit_delay
        self.cache: Dict[str, Optional[Definition]] = {}
        self.cache_file = Path(cache_file) if cache_file else None
        self._cache_modified = False
        
        # Load persistent cache if available
        if self.cache_file:
            self._load_cache()
    
    def _load_cache(self) -> None:
        """Load the persistent cache from disk."""
        if not self.cache_file.exists():
            logger.debug(f"No cache file found at {self.cache_file}")
            return
        
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Convert JSON dict back to cache with Definition objects
            for key, value in cache_data.items():
                if value is None:
                    self.cache[key] = None
                else:
                    # Reconstruct Definition object from dict
                    self.cache[key] = Definition(**value)
            
            logger.info(f"Loaded {len(self.cache)} cached definitions from {self.cache_file}")
        except (json.JSONDecodeError, IOError, KeyError) as e:
            logger.warning(f"Could not load cache file: {e}. Starting with empty cache.")
            self.cache = {}
    
    def _save_cache(self) -> None:
        """Save the persistent cache to disk."""
        if not self.cache_file or not self._cache_modified:
            return
        
        try:
            # Convert cache to JSON-serializable format
            cache_data = {}
            for key, value in self.cache.items():
                if value is None:
                    cache_data[key] = None
                else:
                    cache_data[key] = asdict(value)
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Saved {len(self.cache)} definitions to cache file")
            self._cache_modified = False
        except IOError as e:
            logger.warning(f"Could not save cache file: {e}")
    
    def lookup_word(self, word: str, language: Optional[str] = None) -> Optional[Definition]:
        """
        Look up a word's definition using the Free Dictionary API.
        
        Args:
            word: The word to look up
            language: Optional ISO 639-1 language code (e.g., 'de', 'fr', 'es'). 
                     Defaults to 'en' if not provided.
            
        Returns:
            Definition object if found, None otherwise
            
        Note:
            Results are cached to avoid redundant API calls.
            Rate limiting is automatically applied.
        """
        if not word or not word.strip():
            logger.warning("Empty word provided for lookup")
            return None
            
        # Clean and normalize the word
        word_clean = word.strip().lower()
        lang = language or 'en'
        
        # Cache key includes language
        cache_key = f"{lang}:{word_clean}"
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Apply rate limiting
            time.sleep(self.rate_limit_delay)
            
            # Make API request with language-specific endpoint
            url = f"https://api.dictionaryapi.dev/api/v2/entries/{lang}/{word_clean}"
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                result = self._parse_api_response(data, word)
                self.cache[cache_key] = result
                self._cache_modified = True
                return result
                
            elif response.status_code == 404:
                logger.info(f"Word '{word}' not found in {lang.upper()} dictionary")
                self.cache[cache_key] = None
                self._cache_modified = True
                return None
            else:
                logger.warning(f"API error for '{word}': HTTP {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for '{word}'")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error looking up '{word}'")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error looking up '{word}': {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error parsing definition for '{word}': {e}")
            return None
    
    def _parse_api_response(self, data: list, word: str) -> Optional[Definition]:
        """
        Parse the API JSON response into a Definition object.
        
        Args:
            data: JSON response data from the API
            word: The original word being looked up
            
        Returns:
            Definition object or None if parsing fails
        """
        try:
            if not data or len(data) == 0:
                return None
                
            first_entry = data[0]
            
            # Get meanings
            if 'meanings' not in first_entry or len(first_entry['meanings']) == 0:
                return None
                    
            first_meaning = first_entry['meanings'][0]
            pos = first_meaning.get('partOfSpeech', None)
            
            # Get the first definition
            if 'definitions' not in first_meaning or len(first_meaning['definitions']) == 0:
                return None
                
            first_def = first_meaning['definitions'][0]
            definition_text = first_def.get('definition', '')
            example = first_def.get('example', None)
            
            if not definition_text:
                return None
            
            return Definition(
                word=word,
                part_of_speech=pos,
                definition=definition_text,
                example=example,
                source="Free Dictionary API"
            )
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Error parsing API response: {e}")
            return None
    
    def lookup_batch(self, entries: List) -> Dict[str, Optional[Definition]]:
        """
        Look up multiple words in batch.
        
        Args:
            entries: List of VocabEntry objects or tuples of (word, language)
            
        Returns:
            Dictionary mapping words to their Definition objects (or None if not found)
        """
        results: Dict[str, Optional[Definition]] = {}
        
        logger.info(f"Looking up {len(entries)} word(s)...")
        
        for i, entry in enumerate(entries, 1):
            # Handle both VocabEntry objects and simple strings for backwards compatibility
            if isinstance(entry, str):
                word = entry
                language = None
            else:
                word = entry.word
                language = entry.language
            
            logger.info(f"  [{i}/{len(entries)}] Looking up: {word}" + 
                       (f" ({language.upper()})" if language else ""))
            definition = self.lookup_word(word, language)
            results[word] = definition
        
        # Save cache after batch lookup
        self._save_cache()
        
        return results
    
    @staticmethod
    def get_fallback_definition(word: str) -> str:
        """
        Generate a fallback message when definition can't be found.
        
        Args:
            word: The word that couldn't be defined
            
        Returns:
            A placeholder definition string
        """
        return "[Definition not found - please verify spelling or add manually]"


if __name__ == "__main__":
    """Command-line interface for testing the lookup service."""
    import sys
    from typing import List
    
    # Use command-line args or default test words
    test_words: List[str] = (
        sys.argv[1:] if len(sys.argv) > 1 
        else ["equerry", "flummeries", "googly"]
    )
    
    lookup = DefinitionLookup()
    results = lookup.lookup_batch(test_words)
    
    print("\n" + "="*60)
    print("RESULTS:")
    print("="*60 + "\n")
    
    for word, definition in results.items():
        if definition:
            print(f"Word: {definition.word}")
            print(f"Part of Speech: {definition.part_of_speech}")
            print(f"Definition: {definition.definition}")
            if definition.example:
                print(f"Example: {definition.example}")
            print()
        else:
            print(f"Word: {word}")
            print(f"Status: Not found")
            print()
