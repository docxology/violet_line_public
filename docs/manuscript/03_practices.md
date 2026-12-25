# Practices

## Recording

The ledger records four states: CONSENTED, DECLINED, WITHDRAWN, and
UNRECORDED [@def:states]. Only states someone actually recorded appear.
WITHDRAWN exists because consent can end; a withdrawal that is honored
promptly is the test of whether the ledger is real.

![Four rows: CONSENTED, DECLINED, WITHDRAWN, and UNRECORDED, each with its gloss; the UNRECORDED row states that absence is recorded, never inferred.](../../output/figures/violet_states.png){#fig:violet-states width=100%}

I retain immutable statement history, including refusals and withdrawals.
`recorded_on` is the capture day; optional `effective_on` is the declared
effective day. Dates are exact calendar days without timezones, inclusive at
review. Future capture or effective evidence is set aside. Same-time conflicts
stay unresolved; input order never decides authority. Supersession references
retain the old statement and require an explicitly older same-boundary record.
Current-as-reviewed use cannot rely on a statement explicitly retired by a
valid replacement effective on or before the review day. Both statements stay
in history; a merely newer row does not win. Uses have no historical-use date.

## Honoring

A recorded decline stays in the ledger — it is never rewritten as
"unreachable" or "silent" [@prop:decline-held]. A recorded scope bounds use;
a wider use needs a fresh record, not an interpretation. A refusal or
withdrawal with an empty material identifier blocks material-specific use
documentation for that party unless a valid supersession retires it; it does
not match every material.
The withdrawal predicate requires a usable declared capture date, the declared
effective date if supplied, and an available removal/fencing-note reference.
Undated withdrawals stay visible but cannot account for that predicate.
Recording-only rules retain their separate semantics. Reference availability
does not establish actual removal or prompt action.

## Bounding

Consent travels with the material. The downstream rule requires the scope
to be visible wherever the material goes, so a downstream user meets the
same boundary the party set [@prop:downstream].

This is a local documentation check: declared uses bind statement and material
identifiers, verbatim scope and explicit purpose/audience/channel or other
scope annotations. Transfers additionally declare destination and scope
reference. Party identifiers are trimmed before normalization and comparison.
Duplicate statement identifiers are reported for every party that carries the
identifier, and a supersession reference to a shared identifier remains
unresolved rather than choosing a row. No parser widens scope and no check
controls offline copying.
Provenance references distinguish self-statements, representation assertions
and unverified third-party reports. Verification and availability remain
declarations unless an external evidence operator actually checks them.

The affected-party manifest declares identification sources, project boundary,
coverage units and limitations. A cohort label supplies no member coverage;
enumerated members need their own records. Missing records produce findings,
never fabricated states. Minimal downstream notices omit raw conversations
and restricted references; an opt-in public scope export records each
notice's state and whether valid explicit supersession retired it. Retention,
correction and tombstone procedures belong to the evidence operator; a digest
is not anonymity.
