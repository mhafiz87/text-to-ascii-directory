# text-to-ascii-directory

The context of rendering plain-text path lists (or scanned folders) into
ASCII directory tree diagrams, as a CLI and a small library.

## Language

**Path line**:
One non-empty line of input describing the route to one **Entry**.
_Avoid_: input path, file path, record

**Entry**:
A named thing in a **Tree**; either a file or a directory.
_Avoid_: node, item, file-or-folder

**Tree**:
A hierarchy of **Entries** under a common top, built by merging **Path lines**.
_Avoid_: trie, structure

**Forest**:
A **Tree** whose **Path lines** share no common top; each top **Entry** gets
its own **Root line**.

**Root line**:
The line of a rendering that carries a top **Entry** (or a synthetic `.` when
root-dot mode is on) with no connector characters.

**Label**:
The rendered text of an **Entry** on a line: bare name or accumulated full
path, plus the trailing `/` when the **Entry** is a directory and
trailing-slash mode is on.

**Glyph set**:
The four connectors — tee, elbow, vert, space — used to draw branches; either
the fancy (box-drawing) set or the plain-ASCII set.
_Avoid_: characters, symbols

**Ignore pattern**:
A glob that drops an entire **Path line** when any of its components matches.
_Avoid_: exclude, filter, skip list

**Scan mode**:
Producing **Path lines** from a real folder on disk instead of from input
text, with the folder's name as the tree's top.
_Avoid_: walk mode, filesystem mode

**Reference output**:
The exact tree the asciitools.com generator produces for the reference input
under its default toggles (fancy, trailing slash, no root dot); the output
contract the tool is pinned against.
