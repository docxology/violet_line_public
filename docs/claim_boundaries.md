# Claim boundaries — register of record

This file registers what the Violet Line's outputs claim and, more
importantly, what they never claim. Claims here are narrow, first person,
and underclaim by design.

## What a verdict claims

An assessment verdict (`ACCOUNTED`, `UNACCOUNTED`, `OUT_OF_SCOPE`) claims
one thing: **at the stated review date, against the stated registry digest,
the kept consent ledger did or did not hold the records each applicable
rule requires.** I derive every verdict from the records submitted; I
derive the digest from the rule content; I derive the review date from the
caller or the system clock. I never fabricate any of these.

## What a verdict never claims

- **Not consent.** `ACCOUNTED` does not mean anyone agreed. It means the
  ledger holds records. A record can be mistaken, coerced, stale, or lies;
  the instrument has no way to know, and does not pretend otherwise.
- **Not permission.** No verdict authorizes an action, a release, or a use
  of anyone's material. Authorization lives with the parties and their
  scopes, not in this package.
- **Not a proxy for consent.** A full-looking ledger is not consent. A
  sparse ledger is not refusal. The verdict checks documentation; it does not
  read minds.
- **Not a scraping mechanism.** Nothing here collects consent; it reviews a
  ledger someone else chose to submit.
- **Not about persons.** Findings describe ledger coverage, not the
  honesty, freedom, or moral standing of any party.
- **Not supplied by allocation or recovery.** Copper's declared cost bearer,
  paid cost, or authorization reference is not agreement to bear that cost.
  Iron's exercise participant or restored service is not affected-party
  consent. Neither instrument grants permission, overrides a recorded decline
  or withdrawal, or compensates for a Red refusal or missing Violet evidence.

## What `UNRECORDED` claims

`UNRECORDED` claims exactly this: no consent record exists in the submitted
ledger for that party. It does not claim the party was never asked, would
refuse, or is being harmed. Absence of a record is a ledger state; I record
it and refuse to infer anything from it.

## What intake set-asides claim

A set-aside note claims a submission could not be read under the declared
rules. It does not judge the submitter. Notes preserve bounded dispositions
and usable party identifiers, not the rejected record's private content.
Malformed JSON record objects retain a usable party identifier when one is
present, and distinct malformed raw inputs keep distinct raw identities.
The submitter must retain original restricted evidence separately; I do not
claim the report stores it.

## Digest and version claims

The registry digest pins rule content, so two reviewers holding the same
digest are reviewing the same rules. A digest change proves the rules were
edited; it does not prove the edit was reviewed or legitimate. The package
version tracks the code surface, not the rules.

## Review revision boundaries

I apply the precedence table in `decision_contract.md`. A malformed or empty
registry cannot establish non-applicability. Proven no-rule scope under a
valid nonempty registry is OUT_OF_SCOPE even with empty evidence. Intake
dispositions survive that outcome. A shipped writing-only empty project is
UNACCOUNTED because writing rules apply.

I check a declared manifest, not exhaustive real-world discovery. Missing
party records produce findings without inventing a person's state. Cohort
labels and representation assertions do not establish individual coverage.
I retain distinct historical refusals and withdrawals; no row-order choice,
party count, other rule or other color compensates for missing evidence.

I check declared use/scope documentation and transfer references locally.
I do not prevent offline copying or verify an external recipient's behavior.
I expose provenance status without certifying honesty, freedom, coercion or
representative authority. A recording-only rule can account for recorded
declines and withdrawals while authorizing nothing.
Current use cannot rely on a statement explicitly retired by valid same-boundary
supersession. A refusal or withdrawal with an empty material identifier blocks
material-specific use documentation for that party unless validly superseded;
an empty material identifier does not satisfy a material-specific consent
match. This does not model historical-use dates. Withdrawal accounting
requires a declared capture date and an available removal/fencing note; it does
not verify that removal happened or was prompt. Undated withdrawals stay
visible and may still satisfy a custom recording-only predicate.


I bound intake by the supported inert types and exported resource constants.
I do not promise unlimited resilience. Native reports are restricted evidence.
The opt-in `violet.scope-notice/1.1` export reports each notice's recorded
`state` and whether valid explicit supersession retired it; it omits structured
party, recorder, and provenance fields, but scope, material identifiers, and
descriptors are copied verbatim and require deliberate disclosure review. It
rejects bare-string collections and blank identifiers. Local access-view tests
do not certify an external evidence service. Digests are identities, not
anonymity. See `privacy.md` for correction, retention and tombstone policy.

The formalism claim ledger binds references, not semantic proofs. Named
positive and adversarial behavior tests in `claim_test_map.md` provide bounded
executable evidence. Pinned witness-consumer tests establish shape admission
and opaque outcome preservation only, not truth, signatures or re-admission.

## Prepared integration inputs

`data/envelopes/` and `data/binding_declaration.json` are **prepared
inputs** to the witness register and line_set. They claim only that this
repo's own API produced them and that they match frozen local copies of the
target schemas. Admission is a maintainer decision made in those
repositories, not something this repo can perform or assert.
