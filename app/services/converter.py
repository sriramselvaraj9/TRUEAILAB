"""
Comprehensive Conversion Service for TRUEAILAB GenAI Assistant
Handles: Unit, Currency, Language, and Data Format conversions
"""
import json
import csv
import io
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
from typing import Dict, Tuple, Optional, Any
import re
from enum import Enum

# Currency exchange rates (mock data - can be updated with real API)
CURRENCY_RATES = {
    "USD": 1.0,
    "INR": 83.50,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "AUD": 1.52,
    "CAD": 1.36,
    "CHF": 0.88,
    "CNY": 7.24,
    "MXN": 17.05,
}

# Language translation dictionary (mock - can be expanded)
LANGUAGE_TRANSLATIONS = {
    "english_to_tamil": {
        "hello": "வணக்கம்",
        "good morning": "காலை வணக்கம்",
        "good night": "இரவு வணக்கம்",
        "thank you": "நன்றி",
        "welcome": "வரவேற்கிறோம்",
        "how are you": "எப்படி இருக்கிறீர்கள்",
        "help": "உதவி",
        "yes": "ஆம்",
        "no": "இல்லை",
    },
    "english_to_hindi": {
        "hello": "नमस्ते",
        "good morning": "सुप्रभात",
        "good night": "शुभ रात्रि",
        "thank you": "धन्यवाद",
        "welcome": "स्वागत है",
        "how are you": "आप कैसे हैं",
        "help": "मदद",
        "yes": "हाँ",
        "no": "नहीं",
    },
}

# Unit conversions
UNIT_CONVERSIONS = {
    # Length conversions
    "km_to_miles": lambda x: x * 0.621371,
    "miles_to_km": lambda x: x * 1.60934,
    "m_to_ft": lambda x: x * 3.28084,
    "ft_to_m": lambda x: x * 0.3048,
    "cm_to_inches": lambda x: x * 0.393701,
    "inches_to_cm": lambda x: x * 2.54,
    # Weight conversions
    "kg_to_lbs": lambda x: x * 2.20462,
    "lbs_to_kg": lambda x: x * 0.453592,
    "g_to_oz": lambda x: x * 0.035274,
    "oz_to_g": lambda x: x * 28.3495,
    # Temperature conversions
    "celsius_to_fahrenheit": lambda x: (x * 9/5) + 32,
    "fahrenheit_to_celsius": lambda x: (x - 32) * 5/9,
    "celsius_to_kelvin": lambda x: x + 273.15,
    "kelvin_to_celsius": lambda x: x - 273.15,
}


class ConversionType(Enum):
    UNIT = "unit"
    CURRENCY = "currency"
    LANGUAGE = "language"
    DATA_FORMAT = "data_format"
    NONE = "none"


class Converter:
    """Main converter class handling all conversion types"""
    
    @staticmethod
    def detect_conversion_type(query: str) -> ConversionType:
        """Detect what type of conversion is requested"""
        query_lower = query.lower()
        query_upper = query.upper()
        
        # Currency conversion patterns
        currency_keywords = ["convert", "exchange", "to usd", "to inr", "to eur", "to gbp", "$", "₹", "€"]
        if any(keyword in query_lower for keyword in currency_keywords):
            if any(currency in query_upper for currency in ["USD", "INR", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "MXN"]):
                return ConversionType.CURRENCY
        
        # Unit conversion patterns
        unit_keywords = ["km", "miles", "kg", "lbs", "m", "ft", "cm", "inches", "celsius", "fahrenheit", "°c", "°f", "convert", "equal to"]
        if any(keyword in query_lower for keyword in unit_keywords):
            return ConversionType.UNIT
        
        # Language translation patterns
        lang_keywords = ["translate", "tamil", "hindi", "english", "what is", "how to say", "meaning"]
        if any(keyword in query_lower for keyword in lang_keywords):
            if any(lang in query_lower for lang in ["tamil", "hindi", "english"]):
                return ConversionType.LANGUAGE
        
        # Data format conversion patterns
        format_keywords = ["json", "csv", "xml", "convert to", "parse", "format"]
        if any(keyword in query_lower for keyword in format_keywords):
            if any(fmt in query_lower for fmt in ["json", "csv", "xml"]):
                return ConversionType.DATA_FORMAT
        
        return ConversionType.NONE
    
    @staticmethod
    def convert_units(query: str) -> Optional[Dict[str, Any]]:
        """Handle unit conversions"""
        try:
            # Extract number and units from query
            match = re.search(r'(\d+\.?\d*)\s*(\w+)\s*(?:to|in)\s*(\w+)', query.lower())
            if not match:
                return None
            
            value = float(match.group(1))
            from_unit = match.group(2)
            to_unit = match.group(3)
            
            # Normalize unit names
            unit_map = {
                "km": "km", "kilometer": "km",
                "miles": "miles", "mile": "miles",
                "m": "m", "meter": "m", "metres": "m",
                "ft": "ft", "foot": "ft", "feet": "ft",
                "cm": "cm", "centimeter": "cm",
                "inches": "inches", "inch": "inches",
                "kg": "kg", "kilogram": "kg",
                "lbs": "lbs", "pounds": "lbs", "pound": "lbs",
                "g": "g", "gram": "g",
                "oz": "oz", "ounce": "oz",
                "c": "celsius", "celsius": "celsius", "°c": "celsius",
                "f": "fahrenheit", "fahrenheit": "fahrenheit", "°f": "fahrenheit",
                "k": "kelvin", "kelvin": "kelvin",
            }
            
            from_unit_norm = unit_map.get(from_unit, from_unit)
            to_unit_norm = unit_map.get(to_unit, to_unit)
            
            # Find conversion key
            conversion_key = f"{from_unit_norm}_to_{to_unit_norm}"
            
            if conversion_key in UNIT_CONVERSIONS:
                result = UNIT_CONVERSIONS[conversion_key](value)
                return {
                    "type": "unit",
                    "original": f"{value} {from_unit}",
                    "converted": f"{result:.2f} {to_unit}",
                    "formula": f"{value} {from_unit} = {result:.4f} {to_unit}"
                }
        except Exception as e:
            return None
        
        return None
    
    @staticmethod
    def convert_currency(query: str) -> Optional[Dict[str, Any]]:
        """Handle currency conversions"""
        try:
            # Extract amount and currencies
            match = re.search(r'(\d+\.?\d*)\s*([A-Z]{3}|[$₹€])\s*(?:to|in)\s*([A-Z]{3}|[$₹€])', query.upper())
            if not match:
                match = re.search(r'(\d+\.?\d*)\s*(?:dollars?|rupees?|euros?|pounds?)\s*to\s*([a-z]+)', query.lower())
            
            if not match:
                return None
            
            amount = float(match.group(1))
            from_curr = match.group(2).upper()
            to_curr = match.group(3).upper()
            
            # Map symbols to codes
            symbol_map = {"$": "USD", "₹": "INR", "€": "EUR", "£": "GBP"}
            from_curr = symbol_map.get(from_curr, from_curr)
            to_curr = symbol_map.get(to_curr, to_curr)
            
            if from_curr in CURRENCY_RATES and to_curr in CURRENCY_RATES:
                rate = CURRENCY_RATES[to_curr] / CURRENCY_RATES[from_curr]
                converted = amount * rate
                return {
                    "type": "currency",
                    "original": f"{amount} {from_curr}",
                    "converted": f"{converted:.2f} {to_curr}",
                    "exchange_rate": f"1 {from_curr} = {rate:.4f} {to_curr}"
                }
        except Exception as e:
            return None
        
        return None
    
    @staticmethod
    def convert_language(query: str) -> Optional[Dict[str, Any]]:
        """Handle language translations"""
        try:
            query_lower = query.lower()
            
            # Detect language pair
            language_pair = None
            if "tamil" in query_lower and "english" in query_lower:
                language_pair = "english_to_tamil"
            elif "hindi" in query_lower and "english" in query_lower:
                language_pair = "english_to_hindi"
            
            if not language_pair:
                return None
            
            # Extract the word to translate
            words_to_translate = []
            for word in query_lower.split():
                if word not in ["translate", "tamil", "hindi", "english", "to", "what", "is", "how", "say"]:
                    words_to_translate.append(word)
            
            if not words_to_translate:
                return None
            
            # Search for translations
            translations = {}
            for word in words_to_translate:
                if word in LANGUAGE_TRANSLATIONS.get(language_pair, {}):
                    translations[word] = LANGUAGE_TRANSLATIONS[language_pair][word]
            
            if translations:
                return {
                    "type": "language",
                    "language_pair": language_pair,
                    "translations": translations,
                    "result": f"Translations: {', '.join([f'{k}={v}' for k, v in translations.items()])}"
                }
        except Exception as e:
            return None
        
        return None
    
    @staticmethod
    def convert_data_format(query: str, data: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Handle data format conversions (JSON, CSV, XML)"""
        try:
            query_lower = query.lower()
            
            # Extract format conversions
            if "json to csv" in query_lower:
                return {"type": "data_format", "conversion": "json_to_csv", "info": "Provide JSON data to convert to CSV"}
            elif "csv to json" in query_lower:
                return {"type": "data_format", "conversion": "csv_to_json", "info": "Provide CSV data to convert to JSON"}
            elif "json to xml" in query_lower:
                return {"type": "data_format", "conversion": "json_to_xml", "info": "Provide JSON data to convert to XML"}
            elif "xml to json" in query_lower:
                return {"type": "data_format", "conversion": "xml_to_json", "info": "Provide XML data to convert to JSON"}
        except Exception as e:
            return None
        
        return None
    
    @staticmethod
    def process_conversion(query: str) -> Optional[Dict[str, Any]]:
        """Main method to process any conversion request"""
        conversion_type = Converter.detect_conversion_type(query)
        
        if conversion_type == ConversionType.UNIT:
            return Converter.convert_units(query)
        elif conversion_type == ConversionType.CURRENCY:
            return Converter.convert_currency(query)
        elif conversion_type == ConversionType.LANGUAGE:
            return Converter.convert_language(query)
        elif conversion_type == ConversionType.DATA_FORMAT:
            return Converter.convert_data_format(query)
        
        return None


def format_conversion_response(conversion_result: Dict[str, Any]) -> str:
    """Format conversion result into a readable response"""
    if not conversion_result:
        return None
    
    conv_type = conversion_result.get("type")
    
    if conv_type == "unit":
        return f"🔄 **Unit Conversion**\n{conversion_result['original']} = {conversion_result['converted']}\n\n📐 Formula: {conversion_result['formula']}"
    
    elif conv_type == "currency":
        return f"💱 **Currency Conversion**\n{conversion_result['original']} = {conversion_result['converted']}\n\n📊 Exchange Rate: {conversion_result['exchange_rate']}"
    
    elif conv_type == "language":
        translations = conversion_result['translations']
        trans_list = "\n".join([f"• {k} → {v}" for k, v in translations.items()])
        return f"🌐 **Language Translation** ({conversion_result['language_pair'].replace('_', ' → ').title()})\n{trans_list}"
    
    elif conv_type == "data_format":
        return f"📋 **Data Format Conversion**\n{conversion_result['conversion'].upper()}\n\nℹ️ {conversion_result['info']}"
    
    return str(conversion_result)
