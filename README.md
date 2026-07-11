# Scientific Calculator

A desktop scientific calculator with one feature most calculators get wrong: the history remembers your **equations**, not just your results. Click any past entry to load it back into the input, edit it, and recalculate. The original stays in the history, so nothing is ever lost.

## Features

- **Editable history**: every calculation is saved as the full equation plus its result. Click an entry to load and edit it. Edited equations are recalculated and added as new entries.
- **Removable history entries**: right-click an entry (or select it and press Delete/Backspace) to remove just that one, without clearing everything else.
- **Persistent memory**: history is saved to disk and survives closing the app.
- **High precision**: 50 significant digits internally, 20 displayed. Floating point behaves the way you'd expect, so `0.1 + 0.2` gives exactly `0.3`.
- **Full scientific function set**: trig and inverse trig (with DEG/RAD toggle), hyperbolics, `ln`, `log`, `exp`, `sqrt`, powers via `^`, factorials via `!`, `pi`, `e`, `mod`, `abs`, `floor`, `ceil`.
- **`ans` variable**: reuse the last result in your next equation, e.g. `2^0.5 + ans`.
- Dark theme with color-coded keys. Type equations directly or use the buttons.

## Installation

### Download a standalone executable (recommended)

Prebuilt executables for every release are on the
[Releases page](https://github.com/M3lbz/sci-cal/releases/latest). No Python
installation is required.

**Windows**

1. Download `sci-calc-<version>-windows-x64.exe`.
2. Double-click to run. Because the executable is not code-signed, Windows
   SmartScreen may warn on first launch — click **More info → Run anyway**.

**macOS**

1. Download `sci-calc-<version>-macos-arm64.zip` (Apple Silicon) or
   `sci-calc-<version>-macos-x64.zip` (Intel).
2. Unzip it and drag `SciCalc.app` to Applications (or anywhere you like).
3. The app is not notarized, so on first launch right-click the app and choose
   **Open**, then confirm. Alternatively, clear the quarantine flag from a
   terminal:

   ```
   xattr -dr com.apple.quarantine /Applications/SciCalc.app
   ```

**Linux**

1. Download `sci-calc-<version>-linux-x64`.
2. Make it executable and run it:

   ```
   chmod +x sci-calc-<version>-linux-x64
   ./sci-calc-<version>-linux-x64
   ```

   The binary is built on the latest Ubuntu LTS runner, so it needs a glibc at
   least that new. On older distros, run from source instead (below).

### Install with pipx or pip

If you have Python 3.8+ with tkinter available:

```
pipx install git+https://github.com/M3lbz/sci-cal.git
sci-calc
```

(or `pip install git+https://github.com/M3lbz/sci-cal.git` into an environment
of your choice). On some Linux distros you may need
`sudo apt install python3-tk` first.

### Run from source

```
git clone https://github.com/M3lbz/sci-cal.git
cd sci-cal
pip install mpmath
python sci_calc.py
```

Tkinter ships with the standard Python installer on Windows and macOS; on some
Linux distros you may need `sudo apt install python3-tk`.

## Usage

Type an equation and press Enter (or click `=`). Examples:

```
sin(30)            -> 0.5        (degrees mode)
2^100              -> 1.2676506002282294015e+30
5!                 -> 120
sqrt(2)            -> 1.4142135623730950488
2^0.5 + ans        -> previous result plus root two
mod(10, 3)         -> 1
```

To edit a past calculation, click it in the history panel on the right. The equation loads into the input box where you can change it and press Enter. The edited version is added as a new history entry.

To remove a single entry, right-click it and choose "Delete entry", or select it and press Delete/Backspace.

The DEG/RAD button switches angle modes for `sin`, `cos`, `tan` and their inverses.

## Where history is stored

History lives in `.sci_calc_history.json` in your home folder (`C:\Users\<you>` on Windows, `~` on macOS/Linux). Delete the file or use the "clear history" button to start fresh.

## Notes

- Expressions are validated against a whitelist before evaluation, so only calculator syntax is accepted.
- Results are real numbers only. Anything with a meaningful imaginary part reports an error rather than a wrong answer.

## Development

Run the test suite (no display needed — the engine is headless):

```
python -m unittest discover -s tests -v
```

Build a local executable:

```
pip install mpmath pyinstaller
pyinstaller --onefile --windowed --name sci-calc sci_calc.py
```

The result lands in `dist/`.

### CI/CD

Two GitHub Actions workflows drive the project:

- **[CI](.github/workflows/ci.yml)** — on every push and pull request, runs the
  test suite on Windows, macOS, and Linux, then does a PyInstaller build smoke
  test on each platform (dev builds are kept as workflow artifacts for 7 days).
- **[Release](.github/workflows/release.yml)** — on every `vX.Y.Z` tag,
  verifies the tag matches `__version__` in `sci_calc.py`, builds executables
  for Windows x64, macOS arm64, macOS x64, and Linux x64, and publishes them
  to a GitHub Release with auto-generated notes.

## Versioning and releases

This project follows [Semantic Versioning](https://semver.org/): given
`MAJOR.MINOR.PATCH`, increment **MAJOR** for incompatible changes (e.g. a new
history file format that old versions can't read), **MINOR** for new
functionality, and **PATCH** for bug fixes.

To cut a release:

1. Bump `__version__` in `sci_calc.py` and add a section to
   [CHANGELOG.md](CHANGELOG.md).
2. Commit, then tag and push:

   ```
   git tag v1.1.0
   git push origin main v1.1.0
   ```

3. The Release workflow builds all four executables and publishes the GitHub
   Release automatically. If the tag doesn't match `__version__`, the pipeline
   fails before building anything.

## License

MIT, see [LICENSE](LICENSE).
