# Plain nested dicts as the tree model

The intermediate structure between parsing and rendering is a plain nested
`dict` mapping each name to `None` (a file) or to its child `dict` (a
directory) — no `Node` class, no dataclasses. A `Node` type is the obvious
choice and was rejected: the model has exactly one consumer (`render`) and one
producer (`parse`), the shape is directly assertable in tests, and the file→dir
promotion rule fits in two readable lines. Do not "fix" this into an OO tree
type without a second consumer that would justify it.
