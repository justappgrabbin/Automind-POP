# Reference Cards

Starting with v0.6, knowledge was split from  `human_design/knowledge.py`  into  `references/`。

Current conventions:

- `references/index.json`  is the index entry point
- `references/types/*.md` Stores Type cards
- `references/authorities/*.md` Stores Authority cards
- `references/profiles/*.md` Stores Profile cards
- `references/centers/*.md` Stores center cards
- `references/definitions/*.md` Stores Definition cards
- `references/gates/*.md` Stores gate cards
- `references/channels/*.md` Stores channel cards

Markdown card format:

```md
# 57 The Gentle

## Core theme
A summary of one to three sentences.

## Gifts
- ...
- ...

## Signs of imbalance
- ...
- ...

## Career
One paragraph.

## Relationship
One paragraph.

## Decision
One paragraph.

## Growth
One paragraph.
```

Requirements:

1. Do not add YAML front matter.
2. Keep headings and section names stable to facilitate program parsing.
3. The main content is in Chinese; English names are used only for supplementary identification.

Special structure for center cards:

```md
# G Center

## Core theme
...

## Defined
...

## Open
...

## Career
...

## Relationship
...

## Decision
...

## Growth
...
```
