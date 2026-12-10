# Constraints interview (redesign mode)

Read at step 4 of gh-architect, in redesign mode only. Refactor mode skips it.

Ask about what the code can't tell you. For each interface a likely redesign would
touch:

- **Consumers**: only code in this repository, other internal teams or services, or
  external users and clients?
- **Data**: stored data, schemas, or serialized formats that must survive or migrate?
- **Commitments**: versioning and deprecation promises, SLAs, published docs?
- **Coexistence**: can the old and new forms run side by side for a while?
- **Capacity**: how much change can the team (and its agents) absorb, and by when?
- **Known future requirements**: specific things that are actually coming
  ("multi-tenancy next year", "a second storage backend"). Only these count when
  judging future-proofing.
- **Stability**: is the project early enough that decisions are expected to be revisited
  soon? Then prefer options that are cheap to reverse, and big-bang changes over
  long expand–contract sequences when every consumer is in the repository.

The answers go into the brief's Constraints section, and step 6 picks migration
strategies from them (consumers, coexistence).
