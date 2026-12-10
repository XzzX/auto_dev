# The living design doc

The one document describing the current design: `ARCHITECTURE.md` at the root, unless
`CLAUDE.md` or `AGENTS.md` names another file. If missing, gh-design-doc or the first
stage that changes the design creates it.

Its shape follows matklad's "ARCHITECTURE.md" (2021): a short map for a reader who codes
but doesn't know this codebase, saying *where* the thing that does X is and *what* it
may not do.

- **Current state only**: no dates, no history, no "we moved from X to Y".
- **Only what changes rarely**: coarse modules, their relations and invariants. A fact
  most PRs in an area would change belongs in the code.
- **Names, not links**: files, modules, types (`` `BlobStore` ``, `` `src/store/` ``),
  findable by symbol search; no hyperlinks or line numbers. Every name must exist.
- **Updated in the same PR** that changes what it states (the code reviewer checks).
  Drift is caught by a periodic gh-design-doc refresh.
- **Short**: about a screen per area, readable in one sitting.

The project's `CLAUDE.md` should say: "Only `ARCHITECTURE.md` and the code describe the
current design." Propose the line if missing.

## Sections

In this order; empty ones are left out, except the last two.

1. **Bird's eye view**: the problem and the shape of the solution in one or two
   paragraphs: what goes in, what comes out, the main stages.
2. **Code map**: the coarse modules, a short paragraph each (what it does, the files or
   types worth knowing, its dependencies), the layer boundaries, and **architectural
   invariants**, especially absences invisible in the code ("nothing in `model/`
   imports from `views/`", "`parser` does no I/O"), naming the test or lint rule that
   checks one.
3. **Cross-cutting concerns**: errors, logging, configuration, concurrency,
   persistence, testing (where, which kinds, how to run), where the project has one
   answer.
4. **Boundaries and rules**: below.
5. **Deliberate choices**: below.

## Boundaries and rules

The map for where a bug may sit and what a change must keep true; gh-bug and gh-audit
start their search here.

- **Boundaries**: where input enters or state leaves where it was built (public entry
  points, persistence, process or network boundaries, copies, caches, plugins), each
  with its routes and the kinds of input that cross it.
- **Rules**: one sentence each, as a guarantee, with the one place that enforces it (or
  "per input, because …") and the test that protects it.

One line per entry, no bug history. Entries change through a stage's `## Design doc`
section: a fix restoring an unlisted rule adds it; one moving enforcement updates it.
Coding pitfalls go in `CLAUDE.md`.

## Deliberate choices

Designs the project decided **not** to adopt, or to keep, each with its reason, so later
reviews don't keep re-proposing them.

- Two or three sentences each, as current state: "Parsing and validation stay separate
  modules: the CLI validates without parsing." No dates, no "we considered".
- Only **load-bearing** reasons; not "not worth it now" or the self-evident.
- gh-architect, gh-feature and gh-deepen don't re-propose what an entry rules out unless
  its reason no longer holds, and then name the entry.
- The PR that makes a reason untrue removes or updates the entry; the code reviewer
  checks both directions. Entries are added through a stage's `## Design doc` section.

**ADRs** only when the user asks (decisions expensive to reverse). If the project keeps
ADRs, follow its numbering and format, and mark superseded ones.
