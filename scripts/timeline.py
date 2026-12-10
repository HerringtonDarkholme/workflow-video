#!/usr/bin/env python3
"""Print each unit's start and length in the film, from the recordings
(narration.timeline(), which mirrors src/durable/film.hd)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narration  # noqa: E402

for _, ch, _, units, _ in narration.timeline():
    for u, start, rec in units:
        print(f"{u} {ch} start {start:8.2f} len {rec['seconds']:6.2f}")
print(f"total {narration.length():.2f}")
