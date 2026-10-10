# album-curator — user guide

Build a **diverse** photo album **manifest** from a directory of images.

## What it does

`album-curator` scans a directory for images, reads sidecar tag files
(`<file>.tags.json` — the media-tagger convention), and picks a diverse
subset so no single tag dominates the album. It writes the album as a
JSON **manifest**.

## Usage

```sh
python3 curator.py photos/ --out album.json
python3 curator.py photos/ --size 20 --out album.json
```

- `dir` — directory of images to curate.
- `--size N` — max photos in the album (default 10).
- `--out PATH` — output manifest JSON path (required).

## How diversity works

The curator does **round-robin** selection across tag groups: it cycles
through the distinct **tags** present in the directory, taking one photo
per tag per round, until it reaches `--size`. Photos without tags fall
into an untagged group. This keeps the album varied instead of 10 shots
of the same sunset.

## Manifest format

The manifest is a JSON object with the album entries:

```json
{"album": [{"file": "img_001.jpg", "tags": ["sunset", "beach"]}, ...]}
```

## Notes

- Tag your photos first with `media-tagger` (`tagger.py`) — untagged
  directories still curate, but diversity is only as good as the tags.
- No network, no model calls. Deterministic given the same directory.
