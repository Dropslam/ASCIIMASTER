"""ASCIIMASTER - LLM Training Data Collector"""

__version__ = "1.0.0"
__author__ = "ASCIIMASTER Contributors"

from .crawler import WebCrawler
from .copyright_checker import CopyrightChecker
from .language_detector import LanguageDetector
from .classifier import ContentClassifier
from .storage import DataStorage
from .dashboard import CollectionDashboard, SimpleDashboard

__all__ = [
    "WebCrawler",
    "CopyrightChecker",
    "LanguageDetector",
    "ContentClassifier",
    "DataStorage",
    "CollectionDashboard",
    "SimpleDashboard",
]
