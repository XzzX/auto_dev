# The living design doc

Part of the gh-workflow conventions (`conventions.md`, same directory).

The repository has one document that describes the current design:
`ARCHITECTURE.md` at the root, unless the project's `CLAUDE.md` or `AGENTS.md` names
another file. If it doesn't exist, the first stage that changes the design creates it.

- **Current state only.** "Storage goes through `BlobStore`", never "we moved from X to
  Y". No dates, no history, no "previously".
- **Updated in the same PR** that changes a decision. The code reviewer checks it.
- **Short**: about a screen per area. If a section grows past that, it's becoming a
  plan archive; cut it back to what a new reader needs.

The project's `CLAUDE.md` should say: "Only `ARCHITECTURE.md` and the code describe the
current design." Propose adding that line if it's missing.

## Boundaries and rules

The design doc has a `## Boundaries and rules` section: the repository's map for finding
where a bug may sit and what a change must keep true. gh-bug and gh-hunt start their
search from it.

- **Boundaries**: where input enters, or state leaves the place it was built (public
  entry points, persistence, process or network boundaries, copies, caches, plugin
  interfaces), each with the routes across it and the kinds of input that cross it.
- **Rules**: one sentence each, as a guarantee, with the one place that enforces it (or
  "per input, because …") and the test that protects it.

One line per entry, current state only, no bug history. Entries change like any other
design doc change, through a stage's `## Design doc` section: a fix that restores an
unlisted rule adds it with its one place; a fix that moves enforcement updates the line.
Coding pitfalls ("never truth-test user values") go in `CLAUDE.md`, not here.

## Deliberate choices

The design doc ends with a `## Deliberate choices` section: designs the project has
decided **not** to adopt, or to keep as they are, each with the reason. It exists so
that later reviews, human or agent, don't keep proposing the same thing.

- One entry per choice, two or three sentences: what stays as it is (or isn't done),
  and the reason, written as current state: "Parsing and validation stay separate
  modules: the CLI validates without parsing." No dates, no "we considered".
- Only **load-bearing** reasons, ones a future reader needs in order not to re-suggest
  the same change. "Not worth it right now" and self-evident reasons don't belong here.
- Every skill that proposes designs (gh-architect, gh-feature, gh-deepen) reads this
  section and doesn't re-propose what it rules out, unless the reason no longer holds;
  then it says so explicitly and names the entry.
- When the reason stops being true, the PR that changes the design removes the entry.
  The code reviewer checks both directions: a change that contradicts an entry must
  remove or update it.
- Entries are added like any other design doc change: through a stage's
  `## Design doc` section, so they land in a reviewed PR.

**ADRs** are written only when the user asks, typically for decisions that are
expensive to reverse (stored data formats, APIs others depend on). If the project
already keeps ADRs, follow its numbering and format, and mark superseded ones as such.
