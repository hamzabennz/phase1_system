"""
Configuration settings for Phase 1 Investigation System
"""

# Model Configuration
DEFAULT_MODEL = "gemini-2.5-flash"  # or "mistralai/Mistral-7B-Instruct-v0.2"
GEMINI_API_KEY = "AIzaSyDOj3RPfvSmZM7MIRBTL2VzcGVBqpcpSbA"

# Cache Configuration
HF_CACHE_DIR = "/home/jovyan/hf_cache"

# Search Agent Configuration
SERP_API_KEY = None  # Set your SERP API key
MAX_SEARCH_RESULTS = 10

# Filter Configuration
RELEVANCE_THRESHOLD = 0.7

# Human-in-the-Loop Configuration
AUTO_APPROVE = False  # Set True to bypass human review (not recommended)

# Output Configuration
OUTPUT_DIR = "./investigation_outputs"
