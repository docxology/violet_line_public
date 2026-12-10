# Abstract

Violet Line helps project stewards and reviewers check whether a dated dossier
documents the people and groups in its declared affected-party roster. The
input is a bounded JSON submission with project tags, the roster, statements,
declared uses, and evidence references, together with a calendar review day.
The evaluator checks intake, applicability, coverage, statement history, and
use against a versioned rule registry. It produces a native assessment with
retained statements and findings, and can wrap a completed review in a
digest-bound transport envelope. ACCOUNTED identifies satisfaction of every
applicable documentation predicate. UNACCOUNTED identifies a gap or
indeterminate applicability. OUT_OF_SCOPE identifies known tags that match
no predicate in a valid, nonempty registry. These outcomes describe the
dossier. Agreement, permissions, and judgments about real-world coverage
remain with the affected parties and governing process. A synthetic quotation
review exercises missing-party, scope, and date boundaries. The examples and
tests establish behavior for declared cases. Empirical evaluation with real
projects remains future work.
