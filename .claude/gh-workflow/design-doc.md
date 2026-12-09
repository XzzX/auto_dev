# The living design doc

Part of the gh-workflow conventions (`conventions.md`, same directory).

The repository has one document that describes the current design:
`ARCHITECTURE.md` at the root, unless the project's `CLAUDE.md` or `AGENTS.md` names
another file. If it doesn't exist, gh-design-doc writes the first version, or the first
stage that changes the design creates it.

Its shape follows matklad's essay "ARCHITECTURE.md" (2021): a short map of the country,
not an atlas of each state. It is for a reader who knows how to code but not this
codebase, and wants to know *where* the thing that does X is and *what* it may not do.

- **Current state only.** "Storage goes through `BlobStore`", never "we moved from X to
  Y". No dates, no history, no "previously".
- **Only what changes rarely.** Coarse modules, how they relate, and the invariants
  between them; not the internals of a module. If a fact would change in most PRs
  that touch an area, it belongs in the code (module docs, comments), not here.
- **Names, not links.** Name files, modules and types (`` `BlobStore` ``,
  `` `src/store/` ``) so a reader can find them with symbol search; don't add
  hyperlinks or line numbers, which go stale without anyone noticing. Every name must
  exist in the code.
- **Updated in the same PR** that changes something the doc states. The code reviewer
  checks it. Because the doc is coarse, most PRs don't touch it. Drift that slips
  through is caught by a periodic refresh with gh-design-doc (a couple of times a year,
  or after a large plan lands).
- **Short**: about a screen per area, the whole doc readable in one sitting. If a
  section grows past that, it's becoming a plan archive; cut it back to what a new
  reader needs.

The project's `CLAUDE.md` should say: "Only `ARCHITECTURE.md` and the code describe the
current design." Propose adding that line if it's missing.

## Sections

In this order. Sections that would be empty are left out, except the last two.

1. **Bird's eye view**: the problem the project solves and the shape of the solution,
   in one or two paragraphs: what goes in, what comes out, the main stages in between.
2. **Code map**: the coarse modules (directories, packages, crates, services), each
   with a short paragraph: what it does, the few files or types worth knowing, what it
   depends on. Say where the boundaries between layers are, and state **architectural
   invariants**, especially those that are an absence and so invisible in the code:
   "nothing in `model/` imports from `views/`", "`parser` does no I/O". Invariants that
   a test or lint rule checks name it.
3. **Cross-cutting concerns**: how the code as a whole handles errors, logging,
   configuration, concurrency or cancellation, persistence, and testing (where the
   tests live, which kinds exist, how to run them), each where the project has one
   answer for it.
4. **Boundaries and rules**: below.
5. **Deliberate choices**: below.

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
