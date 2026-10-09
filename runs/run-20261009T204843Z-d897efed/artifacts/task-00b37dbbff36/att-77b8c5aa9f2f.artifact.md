# relnotes

`relnotes` turns a range of git history into ready-to-review release notes.

Point it at a revision range, and it collects the commits, groups them, and
writes a Markdown document you can paste into a changelog, a GitHub release, or
a status update. The mechanical parts — reading git, parsing commits, ordering
sections, assembling the final Markdown — are pure functions over their inputs.
The only non-deterministic step is prose drafting, where a language model is
asked to write the narrative sections from the structured commit data.
Everything else is reproducible: the same range and the same configuration
produce the same structure and the same ordering every time.

## What it does

- Reads a revision range from the current git repository.
- Parses commits into structured records (subject, body, author, date, files
  touched, and any referenced issue keys).
- Classifies and sorts those records into a stable section layout.
- Assembles the final Markdown, including headings, bullet lists, and links.
- Optionally drafts prose summaries for the sections that benefit from them.

Because classification, sorting, and assembly are deterministic, you can diff
two runs and expect them to match. If a run differs, the difference comes from
new commits in the range or from the drafting step — not from the ordering
logic.

## Installation

Clone the repository and install it with your package manager, or run it
directly from a checkout. A typical local install:

```sh
git clone https://example.com/relnotes.git
cd relnotes
make install
```

Confirm the install and see the available flags:

```sh
relnotes --help
```

If you prefer to run it without installing, invoke it from the checkout:

```sh
./relnotes --help
```

The tool expects to be run inside a git working tree. It reads the repository at
the current directory unless you tell it otherwise.

## Usage

Generate release notes for everything since the last tag:

```sh
relnotes v1.2.0..HEAD
```

Write the result to a file instead of standard output:

```sh
relnotes v1.2.0..HEAD --out RELEASE_NOTES.md
```

Generate notes for an explicit pair of revisions:

```sh
relnotes v1.1.0..v1.2.0
```

Generate notes for the most recent commits only:

```sh
relnotes HEAD~20..HEAD --out notes.md
```

Write to standard output for piping into another tool:

```sh
relnotes v1.2.0..HEAD --out - | less
```

When `--out` is omitted, the document is printed to standard output. When
`--out` names a file, the file is written in full, replacing any previous
contents, and the path is reported on standard error.

## Exit codes

| Code | Meaning |
| ---- | ------- |
| `0`  | Success. The document was produced and written. |
| `2`  | Usage error. The arguments were malformed, or required context was missing. |

A usage error means the request never reached the point of producing a
document: an unparseable revision range, an unknown flag, or a missing
repository all fall into this category. The message on standard error describes
what was wrong and, where possible, what was expected.

## Deterministic and language-model parts

The pipeline splits cleanly in two.

**Deterministic.** Reading the repository, parsing each commit, extracting
issue keys, classifying entries, ordering them, and assembling the final
Markdown are all pure functions. Given the same commit data, they return the
same result on every run, on every machine. Section order is fixed by
configuration, not by iteration order. Two runs over an unchanged range produce
byte-identical output for this half of the work.

**Language-model.** Prose drafting is the one step that consults a model. It
receives the structured commit records and returns narrative text for the
sections marked as prose. It has no access to the repository and cannot change
structure, ordering, or which entries appear. If the model is unavailable, the
run still completes with the deterministic sections intact; only the drafted
prose is absent.

That boundary is deliberate. Facts about the release come from git, so they are
auditable and stable. Wording comes from the model, so it reads well and stays
easy to revise — and any rewrite of the drafted prose never disturbs the
underlying facts.