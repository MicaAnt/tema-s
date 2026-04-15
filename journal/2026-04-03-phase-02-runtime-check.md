# Phase 02 Runtime Check

Date: 2026-04-03

## Goal

Confirm that Plan `02-06` is alive at runtime:

- the adapter loads the real model
- morphing returns `decoded-morph-real`
- symbolic notes are produced
- the focused pytest suite completes

## Smoke Test

Command:

```bash
cd /workspace/tema-s
source .venv/bin/activate
python - <<'PY'
from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter

pair = load_two_sources(
    "./temas/midiFiles/Nazareth1.mid",
    "./temas/midiFiles/Paganini1.mid",
    metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
)

adapter = TemaSModelAdapter().load_model()
run = adapter.morph(pair, morph_count=2)

print(run.results[0].decoded_output.payload["status"])
print(len(run.results[0].decoded_output.payload["symbolic_notes"]))
print(run.results[0].decoded_output.payload["symbolic_summary"])
PY
```

Observed result:

- status: `decoded-morph-real`
- symbolic note count: `55`
- symbolic summary: `{'note_count': 55, 'chunk_count': 1, 'chunk_note_counts': [55], 'bars': 2, 'morph_count': 2, 'position': 1}`

Warnings observed:

- `torch.load(..., weights_only=False)` future warning from vendored PolyDis loader
- `pretty_midi` warning about tempo/key/time-signature events on non-zero tracks

## Focused Pytest

Command:

```bash
python -m pytest tests/test_real_morph_pipeline.py -q
```

Observed result:

- `3 passed`
- runtime: about `76s`
- same `torch.load` future warning repeated in test output

## Conclusion

`02-06` passed technical runtime validation.

This does **not** mean Phase 2 is approved. It means the project can now move to `02-07` and integrate the real morph pipeline into the front end.
