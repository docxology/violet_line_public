# Definitions and implementation properties

The definitions specify the declared domain and intended review behavior.
The propositions below are implementation claims over that domain. Native
positive and adverse cases exercise them. The source provides neither a
machine-checked proof nor empirical evidence about participants.

::: {.definition #def:violet-ledger title="Consent ledger"}
A raw submission for project $P$ is an ordered finite sequence of records
$r = (\text{party}, \text{state}, \text{scope}, \text{date})$ where
$\text{state} \in \{\text{CONSENTED}, \text{DECLINED}, \text{WITHDRAWN},
\text{UNRECORDED}\}$. Normalized history is the set of distinct kept
statements, with dates, evidence references, material and scope annotations
where supplied. Intake preserves declaration order; semantic findings are
canonical. A missing manifest party produces MISSING_PARTY_RECORD, never an
invented UNRECORDED statement. The submitter may explicitly record UNRECORDED.
:::

::: {.definition #def:intake title="Staged intake"}
Within the bounded decoded-input domain, intake is a total function
$I: R \to R_{\text{kept}} \times F$ returning the kept records and the
ordered disposition sequence, one finding per submitted record. In the
implementation, `run_intake` returns `(kept, dispositions)`: the kept records
and the ordered intake findings. Each intake finding is $f = (\text{code},
\text{party}, \text{detail})$. A KEPT disposition emits both a kept record and
a KEPT finding; every set-aside emits only its finding. Party identifiers are
trimmed for normalization and comparison. The exact code vocabulary is listed
below rather than in a single wide mathematical expression:

- `KEPT`
- `SET_ASIDE_MALFORMED`
- `SET_ASIDE_UNREADABLE_DATE`
- `SET_ASIDE_FUTURE_DATE`
- `SET_ASIDE_UNKNOWN_STATE`

Each supported item has one disposition; no state is invented. Whole-file
decode failures and over-limit batches have report-level diagnostics. This
does not assert survival of arbitrary executable input or memory exhaustion.
:::

::: {.definition #def:verdict title="Verdict"}
The verdict is determined by the precedence table in the Method and the
canonical contract `docs/decision_contract.md`. Invalid or empty registries,
indeterminate applicability and failed input boundaries return UNACCOUNTED.
For a valid nonempty registry and known project tags, no applicable rule
means OUT_OF_SCOPE even with empty or fully set-aside evidence. Otherwise
ACCOUNTED requires every applicable documentation predicate to be satisfied;
an empty kept ledger under applicable rules is UNACCOUNTED. No outcome is
clearance, and no party or rule compensates for another's unmet obligation.
:::

::: {.definition #def:states title="Recorded states"}
The state set $S$ contains exactly the states a party's record may carry.
$\text{UNRECORDED} \in S$ records that no consent record exists; it is a
record of absence, not an inference about the party.
:::

::: {.proposition #prop:not-permission title="Non-permission"}
No verdict grants, implies, or encodes permission. For all $V$, projects
$P$, and actions $a$: $V(P, \mathcal{R}) = \text{ACCOUNTED} \nRightarrow
\text{permitted}(a \mid P)$.
:::

::: {.proposition #prop:fail-closed title="Fail-closed"}
For every empty or fully set-aside scan with applicable rules, and every
unscorable registry, review returns UNACCOUNTED with diagnostics within the
supported input domain. An unscorable registry has no rule findings;
applicable rules each receive an unmet finding. Proven non-applicability
returns OUT_OF_SCOPE while preserving dispositions. No empty gate passes.
:::

::: {.proposition #prop:decline-held title="Declines persist"}
A record with state DECLINED remains DECLINED in the ledger under every
evaluation path; no rule rewrites, aggregates, or degrades a recorded
refusal. Normalization may collapse an exact duplicate but retains every
distinct refusal and withdrawal, including superseded historical statements.
:::

::: {.proposition #prop:downstream title="Scope travels"}
At the declared use/transfer boundary, the scope predicate checks the exact
statement, material, scope and descriptor annotations; downstream declarations
also require a destination and scope reference. The public scope-export API
rejects unavailable referenced scope. Its `violet.scope-notice/1.1` notices
carry each statement's recorded state and whether valid explicit supersession
retired it. A wider use requires fresh documented evidence. These local
checks neither prevent offline copying nor verify that an external recipient
carries the notice. No scope match grants permission.
:::
