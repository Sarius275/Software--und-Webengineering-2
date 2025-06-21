#!/bin/bash
# clean_pycache.sh for linux
# Script to recursively remove __pycache__ directories
# Excludes .venv folder to avoid breaking virtual environments

echo "Cleaning __pycache__ directories..."

find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} + 2>/dev/null

echo "Cleanup completed!"