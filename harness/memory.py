"""THE LOGBOOK — memory.
Two layers: state lives inside
one run; memory is the notes
handed between runs, like
engineers working in shifts."""

import json
from pathlib import Path


# --- STATE: within one run ---
# The message list itself IS the
# state. We just name it, to make
# the distinction from memory
# explicit for the article.

def new_state(task):
    return [
        {"role": "user",
         "content": task}
    ]


# --- MEMORY: across runs ---
# A tiny JSON file of notes the
# next run can read.

def _path(cfg):
    return Path(cfg.memory_path)


def load_notes(cfg):
    p = _path(cfg)
    if not p.exists():
        return {}
    return json.loads(p.read_text())


def save_note(cfg, key, value):
    notes = load_notes(cfg)
    notes[key] = value
    _path(cfg).write_text(
        json.dumps(notes, indent=2)
    )
    return notes
