# Phase 02 Profiling And Reconciliation

Date: 2026-04-03

## Goal

Measure the real bottleneck instead of continuing to guess, and compare the current app path against a notebook-like minimal path.

## Tooling Added

- `temas/model/profiling.py`

This module profiles two paths:

- `notebook-like`
  - intake
  - load model
  - prepare features
  - build chunk plan
  - encode chunks once
  - decode each family member

- `app-like`
  - intake
  - load model
  - `adapter.morph`
  - `append_run` / preview build
  - compare payload build
  - selected-result audio render

## Short-Form Result: 1 Morph

Using `short_two_bar.mid` against itself with `morph_count=1`:

### Notebook-like

- total: about `33.15s`
- load model: about `8.89s`
- prepare features: about `0.02s`
- encode chunks once: about `0.39s`
- decode family member 1: about `23.19s`

### App-like

- total: about `25.09s`
- load model: near `0s` after cache warmup
- `adapter.morph`: about `22.63s`
- `append_run_build_previews`: about `2.43s`
- `build_compare_payload`: about `0.01s`
- `render_selected_result_audio`: about `0.00s`

## Short-Form Result: 3 Morphs

Using `short_two_bar.mid` against itself with `morph_count=3` in the notebook-like path:

- total: about `100.65s`
- load model: about `8.89s`
- encode chunks once: about `0.39s`
- decode family member 1: about `20.91s`
- decode family member 2: about `32.93s`
- decode family member 3: about `37.50s`

## Main Findings

1. The main bottleneck is not the current lazy audio path.
   - Selected-result audio render is effectively negligible now.

2. The main bottleneck is real model decode inside `adapter.morph`.
   - Even after removing eager family-wide audio, the run is still dominated by decode.

3. The app layer is not adding an order-of-magnitude slowdown by itself.
   - For the short-form 1-morph case, the app-like path is only modestly heavier than the notebook-like path once the model is cached.

4. Preview generation is non-zero but secondary.
   - `append_run_build_previews` is measurable, but much smaller than decode.

5. The cost scales badly with morph count.
   - For `3` morphs, the decode stages dominate almost the entire runtime.

## Reconciliation Reading

The user's intuition was directionally right: the painful runtime did not come mainly from UI audio synthesis.

But the profiling suggests the bigger truth is:

- the expensive part is the repeated real decode path itself
- the app was doing some extra work before, but that was not the primary culprit

So the next optimization pass should target decode-path cost first, not audio UX first.

## Immediate Next Step

Proceed to 02-08 subphase `D` with a performance refactor focused on the decode path:

- inspect whether the current PolyDis decode can be batched across alphas
- inspect whether all family members need full decode immediately
- consider progressive generation of family members instead of all-at-once blocking generation

## Follow-Up Result: First Decode Refactor

An additional performance refactor was attempted in the live adapter path:

- decode batching across alphas inside `adapter.morph`

Measured on the app-like path with `short_two_bar.mid` against itself and `morph_count=3`:

- total: about `42.20s`
- load model: about `9.55s`
- `adapter.morph`: about `28.14s`
- `append_run_build_previews`: about `4.47s`

This is a major improvement over the earlier `3 morphs` notebook-like serial decode measurement of about `100.65s`.

## Updated Reading

The decode path is still the main bottleneck, but batching across alphas in the adapter materially improved the practical runtime of the app-like path.

So the current situation is:

- audio is no longer the main problem
- the app path is materially better than before
- decode is still the next frontier if more speed is needed

## 2026-04-07 Follow-up Optimization

A small safe optimization removed duplicate latent interpolation work in `adapter.morph`: each alpha now computes `(z_chd, z_txt)` once and reuses both tensors for the batched decode inputs.

Short-fixture app-like profile after this pass:

- total: `8.03s`
- load model: `3.13s`
- `adapter.morph`: `3.63s`
- append previews: `1.24s`
- compare payload: `0.01s`
- render first result audio: `0.003s`

This profile uses `tests/fixtures/morphing/short_two_bar.mid`; manual validation on real project MIDI is still required.
