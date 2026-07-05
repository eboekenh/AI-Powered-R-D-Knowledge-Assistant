"""Ensures the project root is importable so `rag` and `utils` packages
resolve correctly regardless of which Streamlit page is executing."""

import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)
