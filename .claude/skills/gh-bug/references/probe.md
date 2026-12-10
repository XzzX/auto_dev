# The instance probe (gh-bug step 6)

Write one **instance probe** in `<repro-dir>` with the Write tool: one script, built
through the public API, printing one line per row with its status. Rows:

- **the reported route, under real conditions** (the real backend, process, file or
  service, not a stand-in); never "not checked": run it, or stop and ask;
- **every applicable search hit**, through its public entry point; one that needs heavy
  setup is "not checked", with what it would take;
- **two or three other kinds of input** the code treats specially, or the design doc
  lists for this boundary;
- **the other-guarantee candidates** from step 5;
- **the cases of a PR or issue** from step 2;
- **one control** shared by all rows: a case the rule must hold for that works on every
  route. A failing control, or a failure that doesn't depend on the input, is a harness
  error: fix it, or report the row as "not checked".

Mark each row `breaks`, `follows` or `not checked` (with the reason). Explain every
surprise before going on (a case that should fail passes, similar inputs differ): it is
often another bug or a harness error.

Record in the brief's Evidence the patterns, where you searched, the probe's rows, and
what you left out and why ("out of scope" needs a reason a reviewer can check). This
list defines what the fix must reach.
