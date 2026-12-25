# Evidence views and disclosure boundaries

I keep raw statement evidence outside public reports. Stable project-scoped
identifiers reduce unnecessary disclosure; they do not guarantee anonymity.
Predictable identifiers and small-domain evidence can be guessed from hashes.

`canonical_assessment` is a restricted native report: it contains the history,
scope text and provenance references. Grant it only to intended reviewers.
`ledger_envelope` contains a report pointer, review date, registry provenance,
outcome and nonclaims, without raw conversations. A public subject identifier
and source references must themselves be reviewed for disclosure.

`public_scope_export` is explicit opt-in for named statement identifiers
supplied as a tuple or list of nonblank Unicode scalar strings; a bare string
or blank identifier is rejected. It returns `violet.scope-notice/1.1`,
containing scope boundaries, material identifiers, descriptors, per-notice
recorded `state`, a `retired` flag for valid explicit supersession, and review
identity. Structured party, recorder, and provenance fields and raw evidence
are omitted. **Scope text, material identifiers, and descriptor values are
copied verbatim and are not sanitized.** Review all of these before choosing
this view: caller-authored text may itself contain names, private conversation,
or restricted evidence URIs. The package cannot detect personal information
in that text. A statement reference that matches zero or multiple history rows,
or a missing scope/material reference, causes export failure. An assessment
outcome in the view never supplies clearance.

`RestrictedEvidence` requires a valid `YYYY-MM-DD` retention date.
`RestrictedEvidence.resolve` demonstrates a local authorized-reviewer view:
an allowed reviewer sees the body; another caller gets PermissionError even
with the reference. This is not a deployed evidence server or a network ACL.
The storage operator must enforce authentication and access controls on the
actual referenced service. No live service authorization was tested here.

Declare a retention end date per evidence item. On correction, keep a new
restricted item referring to the old reference with `correction_of`; never
silently rewrite a previously issued review. On removal, replace retained
personal content with a tombstone view and preserve only the minimal reference,
correction relationship and removal explanation appropriate to the operator's
policy. Reissue the assessment against retained evidence and disclose gaps.
This repository does not promise to store personal data forever, erase remote
copies, or certify legal compliance. Original evidence held outside the
repository and earlier release reports need their own access and retention
decisions.

## Synthetic release examples

Current `data/review_vectors/` and `data/envelopes/` are reproducible synthetic
examples, not real parties, live evidence, or a public release authorization.
Native reports remain restricted evidence: do not publish real dossiers,
restricted provenance locators, source paths, or release receipts. Even a
synthetic transport example needs separate disclosure review before
publication; an empty `source_snapshot_refs` collection is not missing consent
to fill by inference. Historical responses remain restricted and version-bound.
