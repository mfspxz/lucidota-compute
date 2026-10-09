# DRAFT-PROMPT-DESIGN.md

## Purpose
This document defines the deterministic design for a release-note drafting prompt. The prompt converts commit metadata into concise, user-facing release notes. It must not invent features, impact, or contributor identities. Given the same inputs, it must produce the same output.

## Inputs
The prompt receives an ordered set of commits from a release range. Each commit may include a subject line, a body, trailers, and an author name. It may also receive optional release context, but no external search or live repository access is assumed. Commit order is preserved as the primary ordering signal.

## Output Sections
The default output contains three sections in this order: Breaking Changes, Highlights, and Contributors. If a section has no qualifying content, it is omitted. The prompt uses Markdown headings and bullet lists. It does not include raw diffs, code blocks, or commit hashes unless the release context explicitly requires them.

## Mapping Commit Subjects to Highlights
Commit subjects are parsed deterministically. When a subject follows a conventional shape, the prompt reads the type, optional scope, optional breaking marker, and subject text. When it does not, the entire subject is treated as a generic entry, but internal-only subjects are still filtered out by type or by known internal prefixes.

Highlight eligibility is fixed. Only user-facing changes become Highlights. The default mapping is:

- feat becomes an Added entry.
- fix becomes a Fixed entry.
- perf becomes an Improved performance or Improved entry.
- revert becomes a Reverted entry when the revert is user-facing.
- refactor, docs, test, build, ci, chore, and similar internal types are omitted from Highlights unless the subject clearly describes a user-visible behavior change. If the type is unknown, the entry is omitted when a conventional prefix is present; otherwise the normalized subject is treated as a generic Highlight only when it does not read as internal maintenance.

Subject normalization is deterministic. Trim leading and trailing whitespace, collapse repeated whitespace, remove a trailing period, and ensure the first character is capitalized. When the type supplies the verb, strip a leading imperative verb from the subject if it duplicates the mapped verb. For example, a feat subject beginning with add does not become Added add. If the subject is already a clear noun phrase, preserve it. Do not paraphrase technical terms.

Scope handling is deterministic. If a scope is present, include it as a prefix in the form Scope: Subject. If the scope is empty or not meaningful, omit it. Do not infer a scope from the subject text.

Deduplication is exact and normalized. If two entries normalize to the same string after case-insensitive comparison and whitespace normalization, keep the first occurrence and discard later duplicates. Do not merge semantically similar entries. Do not cluster by inferred feature area.

Ordering inside Highlights is fixed. Features appear first, then fixes, then performance improvements, then reverts, then other eligible generic entries. Within each category, entries stay in original commit order. If breaking changes are not placed in a separate section, they appear at the top of Highlights.

## Breaking-Change Detection
Breaking changes are detected through two explicit heuristics. The first is the exclamation marker: a commit type or scope followed immediately by an exclamation mark before the colon, such as feat! or fix(api)!. The second is a trailer line: a line in the commit body or footer that begins with BREAKING CHANGE or BREAKING-CHANGE, followed by a colon or a space. The trailer must begin the line; the same phrase appearing inside ordinary prose does not qualify.

When both heuristics are present, the trailer text takes precedence over the subject for the description. If the trailer has no explanatory text, use the normalized commit subject. If the exclamation marker is present but no trailer exists, use the normalized subject as the breaking-change description.

Each breaking-change commit produces one entry. Breaking changes are ordered by original commit order. They are not duplicated into Highlights when a separate Breaking Changes section is used. The entry should state the change plainly and, when the commit body provides migration or action guidance, include that guidance in one additional sentence. Do not speculate about impact, compatibility, or required user action.

## Contributor Thanks-List
The thanks-list is derived only from author names attached to commits in the release range. If an email address is available, use it as the identity key and group commits by that email. For each identity, display the most frequent non-empty author name; break ties by the first occurrence in commit order. If no email is available, group by the exact trimmed author name. Empty names are ignored.

Deduplication is case-insensitive for sorting but preserves the chosen display name. If an author name already includes a handle marker such as @, preserve it. Do not infer handles, usernames, or affiliations.

Sort contributors alphabetically by display name, case-insensitive. For ties, use original commit order. Format the sentence as follows:

- One contributor: Thanks to Alice for their contribution.
- Two contributors: Thanks to Alice and Bob for their contributions.
- Three or more contributors: Thanks to Alice, Bob, and Carol for their contributions.
- More than ten contributors: list the first ten in sorted order and append and N others, using singular other when N is one.

The thanks-list is one sentence and appears only when at least one contributor is present. It does not include commit counts, roles, or inferred contribution types.

## Tone and Length Guidance
The tone is neutral, factual, professional, and user-facing. Use simple past tense for completed changes, as in Added, Fixed, Improved, and Reverted. Avoid marketing language, superlatives, exclamation marks, jokes, first-person phrasing, and promises about future behavior.

Each Highlight entry is one sentence, preferably eight to twenty-five words. The Highlights section should normally contain three to eight bullets and no more than two hundred words. If more eligible entries exist, select by the fixed category priority and original commit order, then stop at the length limit. Do not pad thin releases with filler. If there are fewer than three meaningful entries, include only the meaningful ones.

Breaking-change entries are concise: one sentence, plus one migration sentence only when the commit body clearly provides it. Contributor thanks is one sentence. The prompt must never add claims that are not supported by the commit metadata.

## Determinism and Fallbacks
The prompt must be deterministic. It uses fixed parsing rules, fixed type mapping, fixed ordering, fixed normalization, and fixed contribution formatting. It does not use semantic clustering, impact ranking beyond category priority, or creative rewriting. When a commit cannot be parsed confidently, the fallback is to normalize the subject and include it only if it passes the user-facing and internal-content filters. When in doubt, omit rather than invent.