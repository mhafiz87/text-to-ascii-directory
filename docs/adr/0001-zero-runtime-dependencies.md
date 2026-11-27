# Zero runtime dependencies

The tool is distributed as a global `uv tool` install where a single cold
install should be fast and trustworthy, and the CLI feature set (a handful of
toggles, one positional) is small. We use only the standard library — argparse
over click/typer, hand-rolled rendering over a tree library — so
`uv tool install` pulls exactly one package and the runtime supply-chain
surface stays zero. Adding a dependency later requires amending this ADR.
