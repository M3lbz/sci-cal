# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-07-11

### Added

- Scientific calculator GUI with dark theme and color-coded keypad.
- Full function set: trig and inverse trig with DEG/RAD toggle, hyperbolics,
  `ln`, `log`, `exp`, `sqrt`, powers via `^`, factorials via `!`, `pi`, `e`,
  `mod`, `abs`, `floor`, `ceil`, and the `ans` variable.
- High-precision arithmetic via mpmath: 50 significant digits internally,
  20 displayed.
- Editable, persistent history: click an entry to load and edit it; history
  survives restarts.
- Delete individual history entries via right-click or Delete/Backspace.
- Selectable/copyable result field.
- Standalone executables for Windows, macOS (Apple Silicon and Intel), and
  Linux, built and published automatically by CI on tagged releases.

[Unreleased]: https://github.com/M3lbz/sci-cal/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/M3lbz/sci-cal/releases/tag/v1.0.0
