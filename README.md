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

## Requirements

- Python 3.8 or newer
- [mpmath](https://mpmath.org/) for arbitrary-precision maths

```
pip install mpmath
```

Tkinter is used for the interface and ships with the standard Python installer on Windows and macOS. On some Linux distros you may need `sudo apt install python3-tk`.

## Running

```
python sci_calc.py
```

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

## License

MIT, see [LICENSE](LICENSE).
