#!/usr/bin/env python3
"""Debug conversion detection"""
import sys
sys.path.insert(0, 'c:\\Projects\\TRUEAILAB')

from app.services.converter import Converter

# Test queries
test_queries = [
    "Convert 50 kg to pounds",
    "convert 50 kg to pounds",
    "5 km to miles",
    "Convert 5 km to miles"
]

print("Testing conversion detection:\n")
for query in test_queries:
    print(f"Query: {query}")
    
    # Test detection
    conv_type = Converter.detect_conversion_type(query)
    print(f"  Detected type: {conv_type}")
    
    # Test conversion
    result = Converter.process_conversion(query)
    print(f"  Result: {result}")
    
    if result:
        from app.services.converter import format_conversion_response
        formatted = format_conversion_response(result)
        print(f"  Formatted: {formatted}")
    
    print()
