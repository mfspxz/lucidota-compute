# TEST CLASSIFICATION — compute/pipeline (R-7 rollout, 2026-10-10)

Tags: **PROPERTY** = security invariant stated without implementation
terms; expectation must NOT change with the implementation (rewrite
needs adversarial/red-team sign-off). **CHANGE-DETECTION** = pins
current behavior; update freely on behavior change; never cited as
proof. **MIXED** = states an invariant AND pins mechanism details (the
pin half is change-detection by nature; split recommended).

Ground rules (from TESTING-DOCTRINE.md): a test asserting exact drift
label strings (`"object-drift:x.y"`) is mechanism-coupled, not a
property test. The batch-21 knock-on (cycle58 globals fingerprinting
rewrote ph_cycle48/53 expectations) is the failure shape this
classification exists to prevent.

## Per-test classification: named files (round-2 lane 5 scope)

### ph_cycle48_test.py (14 tests)

| test | class | note |
|---|---|---|
| test_pristine_no_drift | PROPERTY | "a pristine module is never flagged" |
| test_neutered_data_flagged | PROPERTY | rewritten: len==1 + name membership, no label string |
| test_patched_fn_flagged | PROPERTY | rewritten as above |
| test_added_attr_flagged | PROPERTY | rewritten as above |
| test_removed_attr_flagged | PROPERTY | rewritten as above |
| test_origin_mismatch | PROPERTY | rewritten: len==1 + name membership |
| test_not_loaded_no_drift | PROPERTY | "an unloaded module is never flagged" |
| test_both_sides_opaque_same_type_clean | PROPERTY | honest-unknown classification invariant |
| test_one_side_opaque_is_drift | PROPERTY | rewritten as above |
| test_sysmodules_restored | PROPERTY | baseline never leaks probe names |
| test_canon_deterministic | PROPERTY | split from test_canon_stable (R-7) |
| test_canon_format_pinned | CHANGE-DETECTION | split from test_canon_stable; format pin |
| test_code_ref_seals_audit | MIXED | no-false-drift = PROPERTY; field/attests strings = CHANGE-DETECTION |
| test_refresh_catches_midrun_patch | PROPERTY | rewritten: membership assertions, no label strings |

### ph_cycle52_test.py (9 tests)

| test | class | note |
|---|---|---|
| test_wrapped_fn_flagged | PROPERTY | rewritten: len==1 + name membership |
| test_multilevel_wrapped_flagged | PROPERTY | rewritten as above |
| test_legitimate_decorator_clean | PROPERTY | no false positive on in-source functools.wraps |
| test_defaults_mutation_flagged | PROPERTY | rewritten as above |
| test_kwdefaults_mutation_flagged | PROPERTY | rewritten as above |
| test_closure_contents_flagged | PROPERTY | rewritten as above |
| test_pristine_fn_clean | PROPERTY | "a pristine function is never flagged" |
| test_dryrun_calls_refresh | CHANGE-DETECTION | greps driver source for the call |
| test_refresh_catches_post_start_tamper | PROPERTY | rewritten: membership assertions; stale comment corrected (the "batch21 missed this test" parenthetical was wrong -- the test WAS updated and passes 9/9) |

### ph_cycle53_test.py (9 tests)

| test | class | note |
|---|---|---|
| test_dict_subclass_lying_get_flagged | PROPERTY | rewritten: len==1 + name membership |
| test_list_subclass_is_opaque | MIXED | "never silently comparable" = PROPERTY; canon opaque-tag = CHANGE-DETECTION |
| test_str_subclass_lying_repr_is_opaque | MIXED | as above |
| test_opaque_type_change_flagged | PROPERTY | rewritten: len==1 + name membership |
| test_builtin_swap_flagged | PROPERTY | rewritten as above |
| test_added_opaque_name_flagged | PROPERTY | rewritten as above |
| test_allowlisted_none_transition_is_note | PROPERTY | rewritten: drift empty + name in notes (no label string) |
| test_allowlisted_wrong_type_is_drift | PROPERTY | rewritten: name in drift + never in notes |
| test_pristine_subclass_free_tree_clean | PROPERTY | "pristine tree never flagged" |

### ph_cycle58_test.py (8 tests)

| test | class | note |
|---|---|---|
| test_globals_swap_changes_function_canon | PROPERTY | namespace swap changes the canon (no label strings) |
| test_globals_swap_flags_in_audit | PROPERTY | flagged; restore clears (substring filter, no labels) |
| test_forged_descriptor_seals_opaque_and_drifts | PROPERTY | rewritten: `assert opaque` + drift membership |
| test_forged_descriptor_tag_format_pinned | CHANGE-DETECTION | split (R-7); pins `<opaque:descriptor:` tag format |
| test_honest_classmethod_unwraps_transparent | PROPERTY | split (R-7); honest classmethod never opaque |
| test_honest_classmethod_canon_format_pinned | CHANGE-DETECTION | split (R-7); pins `replay_log=fn(` rendering |
| test_evil_metaclass_changes_class_canon | PROPERTY | evil-metaclass recreation canons differently |
| test_evil_metaclass_flags_in_audit | PROPERTY | flagged; restore clears |

### ph_cycle59_test.py (4 tests)

| test | class | note |
|---|---|---|
| test_forged_lock_tag_no_longer_suffices | PROPERTY | rewritten: forged tag rejected (drift non-empty); the tag-fooling line is setup validation, kept |
| test_sha256_rebind_seals_drift_and_cannot_blind | PROPERTY | rewritten: drift non-empty + evil clone flagged; canon-difference kept |
| test_evil_coordinator_is_type_mismatch_not_a_note | PROPERTY | rewritten: name in drift + never in notes |
| test_honest_lazy_init_still_a_note | PROPERTY | rewritten: no drift + name in notes |

### ph_cycle60_test.py (6 tests)

| test | class | note |
|---|---|---|
| test_tripwire_point_seeded_not_midpoint | PROPERTY | statistical: hash-derived spread, midpoint gone |
| test_tripwire_point_stable_and_edged | CHANGE-DETECTION | pins edge contract (None for n<=1) |
| test_tripwire_point_uniformish | PROPERTY | statistical uniformity (no starved bucket) |
| test_drift_severity_ranking | PROPERTY | ranking order real-drift > noise (truncation depends on it) |
| test_truncate_drift_keeps_severe_entries | PROPERTY | flood never evicts real drift; 64 is the stated cap |
| test_object_added_flood_keeps_real_drift_in_audit | PROPERTY | rewritten: dropped `startswith("object-drift:")` pin; cap + membership |

### adopt_envelope_test.py (7 tests)

| test | class | note |
|---|---|---|
| test_export_envelope_types | PROPERTY | well-formed in-toto/SLSA statement (external standard) |
| test_export_signature_scheme_discriminator | PROPERTY | signatureScheme discriminator carried |
| test_export_subjects_dual_digested | PROPERTY | dual digests verify against recomputation |
| test_export_code_ref_resolved_deps | CHANGE-DETECTION | pins internal dependency URI vocabulary |
| test_export_bespoke_fields_preserved | PROPERTY | export loses nothing |
| test_write_export_deterministic_and_nonmutating | PROPERTY | deterministic; sealed receipt untouched |
| test_export_rejects_non_dict | CHANGE-DETECTION | input-validation edge pin |

### adopt_phaseB_test.py (13 tests)

| test | class | note |
|---|---|---|
| test_build_receipt_carries_signature_scheme | CHANGE-DETECTION | pins receipt schema field |
| test_write_run_files_emits_intoto_export | MIXED | auto-emit = PROPERTY; exact URIs = CHANGE-DETECTION; sealed receipt unchanged = PROPERTY |
| test_write_run_files_refuses_symlink_export | PROPERTY | run-dir writes never follow symlinks |
| test_verify_receipt_accepts_new_field | CHANGE-DETECTION | schema forward-compat pin |
| test_det_adapter_cache_miss_then_hit | CHANGE-DETECTION | miss-then-hit behavior pin |
| test_det_adapter_changed_file_misses | PROPERTY | changed file never serves stale entry |
| test_det_adapter_backward_compat_ctor | CHANGE-DETECTION | legacy constructor shape pin |
| test_handle_check_warn_action | PROPERTY | warn never dead-letters |
| test_handle_check_fail_still_dead_letters | PROPERTY | fail path cannot be swallowed by warn |
| test_handle_check_unknown_unaffected | PROPERTY | unknown never downgraded to warn |
| test_scan_mixed_script_flags_homoglyph | PROPERTY | mixed-script token flagged |
| test_scan_mixed_script_clean_multilingual | PROPERTY | clean multilingual text never flagged |
| test_scan_mixed_script_clean_ascii | PROPERTY | clean ASCII never flagged |

### adopt_severity_cache_test.py (10 tests)

| test | class | note |
|---|---|---|
| test_severity_default_is_fail | CHANGE-DETECTION | pins default (historical behavior) |
| test_severity_vocab_rejects_unknown | PROPERTY | unknown severities rejected, never silent |
| test_gate_action_matrix | PROPERTY | severity -> gate-action decision table |
| test_severity_round_trip | CHANGE-DETECTION | serialization pin |
| test_severity_compat_old_dict | CHANGE-DETECTION | backward-compat pin |
| test_cache_key_stable_and_sensitive | MIXED | input-sensitivity = PROPERTY; 64-hex pins hash choice = CHANGE-DETECTION |
| test_cache_store_lookup_roundtrip | CHANGE-DETECTION | behavior pin |
| test_cache_corrupt_entry_is_miss | PROPERTY | corrupt entries never served |
| test_cache_key_mismatch_is_miss | PROPERTY | non-matching key never hits |
| test_cache_invalidate | CHANGE-DETECTION | invalidate semantics pin |

### adopt_unicode_test.py (9 tests)

| test | class | note |
|---|---|---|
| test_dicp_hangul_filler_stripped | PROPERTY | complete DICP stripped |
| test_dicp_halfwidth_filler_stripped | PROPERTY | complete DICP stripped |
| test_dicp_previously_covered_still_stripped | PROPERTY | no regression on old subset |
| test_skeleton_survives_filler_split | PROPERTY | invisible split cannot hide trigger word |
| test_no_overstrip_legit_text | PROPERTY | no false positives on legit text |
| test_mixed_script_cyrillic_in_latin_token | PROPERTY | flagged with right scripts |
| test_mixed_script_greek_in_latin_token | PROPERTY | flagged with right scripts |
| test_mixed_script_clean_text | PROPERTY | single-script tokens never flagged |
| test_mixed_script_non_string | CHANGE-DETECTION | input edge pin |

**Named-file totals: 90 tests -- 66 PROPERTY / 16 CHANGE-DETECTION / 8 MIXED.**

## Rewrites performed (this round)

1. Exact drift-label-string equality (`== ["object-drift:x.y"]`,
   `startswith("opaque-type-drift:...")`, `any("object-type-mismatch" ...)`,
   `startswith("<opaque:descriptor:")` in the invariant half) replaced with
   name-membership + cardinality assertions across ph_cycle48/52/53/58/59/60.
   These tests are now invariant-stable: a fingerprint-mechanism change no
   longer forces an expectation rewrite (the R-7 failure shape).
2. Two MIXED tests split into PROPERTY + CHANGE-DETECTION halves:
   `test_canon_stable` -> `test_canon_deterministic` + `test_canon_format_pinned`;
   `test_forged_descriptor_seals_opaque_and_drifts` kept as PROPERTY with the
   tag-format pin moved to `test_forged_descriptor_tag_format_pinned`;
   `test_honest_classmethod_still_unwraps` -> `test_honest_classmethod_unwraps_transparent`
   + `test_honest_classmethod_canon_format_pinned`.
3. Every touched test declares its class in its docstring
   (`PROPERTY:` / `CHANGE-DETECTION:` / `MIXED:`), per TESTING-DOCTRINE.md.
4. Comment correction (no expectation change): ph_cycle52's
   `test_refresh_catches_post_start_tamper` carried "(The batch21 follow-up
   updated ph_cycle48/53 for the same knock-on and missed this test.)" --
   false; the test WAS updated (asserts both knock-on entries) and passes
   9/9 as of 2026-10-10. Parenthetical removed.
5. No guardrail weakened: membership assertions keep cardinality where the
   single-tamper hermetic tests had it (exactly one drift entry); the
   knock-on tests keep the multi-entry shape (tampered global + honest
   knock-on functions). No test deleted.

No property-test expectation was rewritten to match new behavior; the
rewrites restate the SAME invariant without mechanism terms. Per the
doctrine, any future expectation change on a PROPERTY test needs
adversarial/red-team sign-off.

## File-level classification: remaining pipeline test files

Verdict key: files are MIXED unless noted. Per-test classification for
these files is queued (not done this round).

- PIPE acceptance suites (`allocate_test`, `checks_test`, `dispatch_test`,
  `driver_test`, `driver_laneA/B/C_test`, `goaltypes_test`, `partition_test`,
  `pipeline_mode_test`, `prompts_test`, `retry_test`, `shadow_test`,
  `synthetic_dispatch_test`, `worker_test`, `workorder_test`,
  `demo_e2e_test`, `fold_separation_test`, `live_adapters_test`):
  mostly CHANGE-DETECTION + mechanism tests (acceptance pins); the
  security-relevant decision tables inside (e.g. tier checks, retry rules)
  contain PROPERTY tests not yet individually tagged. Queued.
- `falsification_test.py`: MIXED -- forgery replays are PROPERTY
  ("a forged prefix never verifies clean"); the rest is change-detection
  + mechanism (per TESTING-DOCTRINE.md).
- `ledger_contract_test.py`: CHANGE-DETECTION (conformance pin).
- `rigor_policy_test.py`: MIXED (policy decision table + gate pins).
- `ph_cycle1..47/49/50/51/54/55/56/57_test.py` (red-team cycle tests):
  MIXED by construction (each wave's tests ad hoc; per TESTING-DOCTRINE.md).
  The cycle58 knock-on history shows these MUST be individually audited
  before any are cited as proofs. Queued.
- `redteam_cycle*_test.py`, `redteam_wave5_test.py`,
  `redteam_wo_battery_test.py`: adversarial regression suites -- MIXED;
  individually they alternate between attack invariants (PROPERTY: "the
  attack fails") and exploit-shape pins (CHANGE-DETECTION). Queued.

## Verification status (2026-10-10, post-rewrite)

- ph_cycle48: 14/14 pass (13 rewritten + 1 new split test).
- ph_cycle52: 9/9 pass. The stale-expectation claim in
  TESTING-DOCTRINE.md ("ph_cycle52 kept a stale property expectation")
  is outdated -- the test was updated and is green; the stale
  "(batch21 ... missed this test)" comment was corrected.
- ph_cycle53: 9/9 pass. ph_cycle58: 8/8 pass (6 rewritten + 2 new
  split tests). ph_cycle59: 4/4 pass. ph_cycle60: 6/6 pass.
- Named ph_cycle files total: 50/50 green post-rewrite.
- adopt_*: 39/39 pass (docstring class declarations added, no
  assertion changes).
