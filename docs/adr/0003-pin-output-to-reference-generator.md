# Output pinned to the upstream reference generator

The rendered format is not our invention: it is pinned, byte-for-byte, to the
**Reference output** of asciitools.com/tree under its default toggles, asserted
by `SITE_TREE` in `tests/test_core.py`. The alternative — defining our own
dialect — was rejected because the point of the tool is drop-in parity with a
generator users already paste into READMEs. Consequence: any behavior change
that breaks parity with the reference generator is a *breaking* change under
the compatibility policy, regardless of how small the visual delta looks.
