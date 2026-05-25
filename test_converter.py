"""Test script for converter"""
from app.services.converter import Converter

# Test queries
test_queries = [
    "Convert 5 km to miles",
    "100 USD to INR",
    "Translate hello to tamil",
    "Convert 70 kg to pounds",
    "30 celsius to fahrenheit",
]

for query in test_queries:
    result = Converter.process_conversion(query)
    print(f"\nQuery: {query}")
    print(f"Result: {result}")
