#!/usr/bin/env python3
"""Download NEON algae composition (DP1.20166.001: phytoplankton, periphyton and seston cell counts) for CRAM and LIRO into data/phytoplankton/.

Run: .venv/bin/python download_phytoplankton.py
"""
import os

from download_inverts import fetch

if __name__ == "__main__":
    fetch(("DP1.20166.001",), os.path.join("data", "phytoplankton"))
