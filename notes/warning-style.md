# Warning Style Guide

## Purpose

Warnings in TEMA-S should help the user understand what the system is doing to the material without interrupting artistic exploration.

## Tone

Warnings must stay short and objective.

Good examples:
- "Meter differs from the model's training setup. Results may be approximate."
- "Input will be quantized to semiquaver resolution."
- "This file exceeds the native segment length. Chunked reconstruction will be used."

Avoid:
- alarmist language
- long technical paragraphs in the main warning panel
- language that blocks experimentation by default

## Timing

Warnings appear in two moments:
1. At upload time, when basic file-level checks can already be detected.
2. After deeper analysis or preprocessing, when segmentation, quantization, or approximation decisions become clearer.

## Structure

Each warning should have:
- a short summary line for the interface
- an optional detail field for later inspection/logging
- a severity level that stays descriptive rather than punitive

## Product Rule

Warnings never block the user from continuing in v1.
They clarify limitations, approximations, or representational risks.

## Language

The app UI is always in English.
Process notes and reflective writing may still be written in Portuguese.
