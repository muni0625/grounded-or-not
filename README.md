# Grounded or not

A small checker for support answers against a plain-text policy. It runs on
Python 3.10+ using only the standard library.

```sh
python3 checker.py examples/policy.txt examples/mixed.txt
```

Pass two UTF-8 files or call `checker.check(reference, answer)` with strings.
The CLI emits a JSON array in answer order. Each entry contains the claim text,
a verdict, and a matching policy quote or `null`. An empty answer yields an
empty array.

| Example answer | Expected verdicts |
| --- | --- |
| `examples/supported.txt` | supported, supported |
| `examples/unsupported.txt` | unsupported |
| `examples/mixed.txt` | supported, supported, unsupported |

Run the two tests with `python3 -m unittest -v`. They cover all three examples,
evidence, answer order, numbered lists, decimal amounts, and a dropped condition.

## How it decides

The checker treats each sentence or nonempty line as one claim unit. It removes
simple list markers and normalizes case, whitespace, and a final period.
A unit is supported when the same normalized unit appears in the policy.
For example, “The return fee is 2.50 USD” receives an unsupported verdict when
the policy adds “for opened items.”

An unsupported verdict means the checker found no direct match. Paraphrases,
contradictions, and off-topic text can all receive that verdict. A compound
sentence gets one verdict, so it can hide which clause was supported. Line
wrapping and abbreviations can also affect splitting. Context carried by a
heading or another sentence can make an exact match misleading. For example, a
line saying “Returns are free” under “Premium members only” may appear supported
when quoted on its own.

## What I would change

I would attach policy headings to the sentences they qualify and require the
answer to preserve those qualifiers. I would test that change with paired
examples where the same sentence appears under different headings.
