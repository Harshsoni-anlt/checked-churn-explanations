# How this tree differs from the one that ran

This repository is an export of the study folder at one commit of a private working history. The results, the raw
outputs, the checker, and the audit packets, keys, labels and comparisons are byte-identical to the ones that
produced the figures. These edits were made for publication, and none of them changes a figure:

- **`explain.py` and `run_all.sh`:** the as-run collection code stopped if one particular other job, named by its
  script, was running on the author's machine. Here that guard reads a `pgrep` pattern from `$PAUSE_IF_RUNNING`, and
  is off when the variable is unset. The comments in `run_all.sh` no longer name that job or the scheduling of the
  author's machine.
- **`PROTOCOL.md`, `audit/AUDIT.md` and `results/RUN_NOTES.md`:** names of other jobs, of people and of private paths
  are replaced with plain descriptions, such as "another job's timing run". No measure, date or figure changed.
- **The two reader briefs in `audit/`:** each local path to the packet file is replaced by a placeholder, and the
  first brief's settings line is replaced by a description of the reader.
- **Left out:** the review reports and a private summary, which name people and private paths. Their must-fix items
  are listed in `PROTOCOL.md` §12, which still cites the report files by name.
- **Added:** `README.md`, `DIFFERENCES.md`, `verify.py`, `LICENSE`, `NOTICE`, `.gitignore` and the CI workflow.

The commit ids cited in `PROTOCOL.md` and `audit/AUDIT.md` belong to the private history, so they cannot be looked up
here.
