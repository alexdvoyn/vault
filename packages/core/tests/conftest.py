"""Shared pytest configuration."""
import sys
from pathlib import Path

# Make the repo root importable so that `packages.core.*` works
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
