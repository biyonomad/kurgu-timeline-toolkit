# Kurgu Timeline Toolkit

Resolve chapter anchors against reordered and retimed edit decisions with Python.

## Problem

A chapter timestamp can point to the wrong content after a cut, reorder or speed change.

## Features

Bidirectional timestamp mapping, repeated source sections, bounded snapping, 30 fps frame conversion and chapter spacing validation.

## Technology

Python 3.10+ and the standard library.

## Architecture

`timemap.py` maps source and output intervals. `chapters.py` resolves anchors and validates chapter duration. The command formats the result as timestamped chapters.

## Installation

Use Python 3.10 or newer. Run the commands from this directory.

## Demo

Run `python3 -m kurgu_timeline` for the built-in synthetic timeline. Pass a JSON file with `total`, `intervals` and `chapters` to use your own clip positions.

## Integrations and privacy

The demo works in memory. A user-supplied plan is read locally. The package has zero external dependencies. This edition requires no account or service configuration.

## Status and scope

Demo edition. This edition covers timing and chapter logic. Media ingestion, assets, render jobs, AI narration, operator profiles and publishing integrations belong to the larger studio. Invalid-plan validation output from the original logic can be in Turkish.

## Tests

Run `python3 -m unittest discover -s tests -v`.

## License

The owner’s licensing decision is pending.
