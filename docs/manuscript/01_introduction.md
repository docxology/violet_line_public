# The review question and adjacent methods

A project reviewer may need to reconcile a roster, several statements recorded
over time, and a request to use a specific item. Violet Line makes that
reconciliation reproducible for a declared scope [@def:violet-ledger].
The reviewer supplies the dossier and chooses the calendar day. The result
explains which documentary obligations are satisfied and which need attention.
Permission remains a matter for the affected parties and the governing process
[@prop:not-permission].

This working paper is the December 24, 2026 edition, version 0.6.0. Its prior
working-paper edition, version 0.5.0, was issued December 10, 2026 and remains
citable at [its historical version DOI](https://doi.org/10.5281/zenodo.25069476).
No version DOI is minted for this 0.6.0 edition; the publication family is
identified by the [concept DOI](https://doi.org/10.5281/zenodo.22833487).

## Where the ledger fits

**Dynamic consent** offers a participant-facing interface to express and update
choices in research networks. Violet receives a privately maintained statement
history and checks it on a review day. A project that needs participants to
record and revisit their own choices benefits from the interactive process in
dynamic consent. A reviewer can separately run Violet on a dossier taken from
that process [@kaye2015dynamic].

**The Data Use Ontology** provides controlled terms for permitted uses of human
biomedical datasets. Its vocabulary supports consistent dataset-level policy
matching. Violet instead checks exact, locally declared descriptors and specific
statements against the roster and material under review. Adopting an external
vocabulary could improve interoperability. The current evaluator compares the
supplied descriptors verbatim [@lawson2021duo].

**ODRL** defines a general model for expressing policy permissions, prohibitions,
duties, and constraints. It fits systems that need a machine-readable policy
language. Violet records documentary gaps and leaves use decisions to the governing
process. **PROV-O** provides an interoperable representation of entities,
activities, and agents. A provenance graph can store a dossier's references.
Violet checks the fields in the submitted references and retains their reported
status [@w3c2018odrl; @w3c2013prov].

For a small, stable roster, a checklist plus a versioned spreadsheet may be
easier to maintain. Violet's extra structure becomes relevant when a reviewer
needs explicit precedence, retained statement history, exact scope comparisons,
and replayable report bytes. The worked fixtures illustrate these properties.
Whether they improve review quality remains an empirical question.

![Three panels: the question 'Who else is affected, and have they agreed?', the consent-ledger job with absence recorded never inferred, and the refusal to become a consent proxy or permission scraper.](../../output/figures/violet_question.png){#fig:violet-question width=100%}
