# media-tagger — user guide

Tag photo files with sidecar JSON tags, then search by tag.

## What it does

`media-tagger` keeps tags in a **sidecar** file next to each media file:
`<file>.tags.json` containing `{"tags": ["sunset", "beach"]}`. The media
file itself is never modified.

## Usage

```sh
python3 tagger.py add photo.jpg sunset beach
python3 tagger.py remove photo.jpg beach
python3 tagger.py show photo.jpg
python3 tagger.py search photos/ sunset
```

Subcommands:

- `add <file> <tags...>` — add one or more tags to the file's sidecar.
- `remove <file> <tags...>` — remove tags from the sidecar.
- `show <file>` — print the file's current tags.
- `search <dir> <tag>` — list files in `<dir>` carrying the tag.

## Sidecar format

Each sidecar is plain **JSON**:

```json
{"tags": ["sunset", "beach"]}
```

Files without a sidecar are treated as untagged.

## Notes

- Sidecars are tiny JSON files — back them up with the photos.
- `album-curator` reads these same sidecars to build diverse albums.
