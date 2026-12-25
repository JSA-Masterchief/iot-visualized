## What this changes

<!-- One or two sentences. Link the issue if there is one: "Fixes #12". -->

## Sources

<!-- For any fact you added or changed: the datasheet or official page, and the page or table you read it from. -->

## Checklist

- [ ] `python tools/check.py --no-models` passes
- [ ] `python -m unittest discover tests` passes
- [ ] Every new fact is in `sources`, and nothing is copied from a different product's datasheet
- [ ] Serial wiring crosses (TX to RX), and no 5 V output goes into a 3.3 V pin
- [ ] I agree my contribution is released under MIT (code) and CC BY-SA 4.0 (content)
