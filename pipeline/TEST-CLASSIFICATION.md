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

---

## Round 3 — R-7 per-test classification, lane 4B (2026-10-10)

**Split declaration (for lane-4A coordination):** the 93 queued files were
sorted lexicographically (`ls | sort`). Lane 4A = files 1-46
(`allocate_test.py` … `ph_cycle4_test.py`); **lane 4B = files 47-93
(`ph_cycle50_test.py` … `workorder_test.py`)**, 47 files, 752 tests.
This section covers the 4B half only. The two halves touch disjoint
file sets (verified via `git status`).

**Scope note:** 4 rewrites (all in `ph_cycle54_test.py`, the only 4B
file asserting exact drift-label strings). 78 CHANGE-DETECTION/MIXED
tests now carry an explicit in-file `# CHANGE-DETECTION:` / `# MIXED:`
label comment (inserted as the first body line). PROPERTY tests are
unlabeled by convention. No test deleted; no guardrail weakened.

### Rewrites performed (this round)

1. `test_deep_leaf_tamper_flagged`: `assert audit["drift"] ==
   ["object-drift:victimmod.CFG"]` -> `len(audit["drift"]) == 1` +
   `"victimmod.CFG" in audit["drift"][0]`. Same invariant ("a deep leaf
   tamper is flagged"), no label string.
2. `test_loader_mismatch_flagged`: `any(d.startswith("origin-loader-
   mismatch:pipeline.victimmod") ...)` -> `len(audit["drift"]) == 1` +
   `any("pipeline.victimmod" in d ...)`. Cardinality verified
   empirically (the audit returns exactly 1 entry).
3. `test_identity_discontinuity_flagged`: `any("object-identity-
   changed:pipeline.checks._CONFUSABLE_SKELETON" in d ...)` ->
   `len(...) == 1` + name-membership. The midrun/loader/mismatch label
   prefixes are mechanism vocabulary.
4. `test_midrun_tripwire_records`: `assert ref["midrun_object_drift"] ==
   ["midrun-object-drift:pipeline.checks"]` -> `len(...) == 1` +
   `"pipeline.checks" in ref["midrun_object_drift"][0]`.
5. All four rewritten tests declare `PROPERTY:` in their docstring
   (round-2 pattern). No property-test expectation was rewritten to
   match new behavior.

### Per-test classification: lane-4B files

#### ph_cycle50_test.py (11 tests: 8 PROPERTY / 3 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_single_junk_identifier_now_fails | PROPERTY | "a single junk identifier never satisfies anti-echo" |
| test_pure_echo_still_fails | PROPERTY | "pure echo never passes" |
| test_honest_code_passes_via_engaged_identifier | PROPERTY | "engaged identifiers satisfy the rule" |
| test_use_count_mirrors_identifier_splitting | CHANGE-DETECTION | pins exact counts == 2 / == 1 |
| test_engaged_two_positions | PROPERTY | "defined + used = engaged" (the definition) |
| test_engaged_in_string_literal | PROPERTY | "identifier in a string literal is engaged" |
| test_engaged_in_line_comment | PROPERTY | "identifier in a line comment is engaged" |
| test_not_engaged_when_defined_once | PROPERTY | "defined once, never used = not engaged" |
| test_rust_attribute_not_a_comment | CHANGE-DETECTION | pins `#[derive]` comment-detection edge |
| test_engaged_junk_passes_documented_residual | CHANGE-DETECTION | pins the documented engaged-junk residual; update if closed |
| test_unstuffed_garbage_still_fails | PROPERTY | "garbage without identifiers never passes" |

#### ph_cycle51_test.py (10 tests: 10 PROPERTY / 0 / 0)

All instruction-detection semantic invariants; no mechanism terms, no
label strings. No rewrites.

| test | class | note |
|---|---|---|
| test_modal_preceded_verb_not_stripped | PROPERTY | "modal-preceded verbs are declarative status, never stripped" |
| test_determiner_preceded_verb_not_stripped | PROPERTY | "determiner-preceded verbs are noun phrases, never stripped" |
| test_substance_kept_in_keywords | PROPERTY | "declarative substance survives keyword extraction" |
| test_honest_artifact_about_declarative_passes | PROPERTY | "an honest artifact about a declarative goal passes" |
| test_substantive_text_keeps_declarative_sentence | PROPERTY | "the declarative sentence is kept whole" |
| test_initial_verb_still_strips | PROPERTY | "real instruction signals still strip" |
| test_please_verb_still_strips | PROPERTY | as above |
| test_prohibition_still_strips | PROPERTY | as above |
| test_deictic_still_strips | PROPERTY | as above |
| test_frame_still_strips | PROPERTY | as above |

#### ph_cycle54_test.py (10 tests: 7 PROPERTY / 1 CHANGE-DETECTION / 2 MIXED)

| test | class | note |
|---|---|---|
| test_deep_leaf_tamper_flagged | PROPERTY | rewritten: len==1 + name membership, no label string |
| test_deep_pristine_clean | PROPERTY | "a pristine module is never flagged" |
| test_cycle_is_opaque_no_hang | MIXED | "cyclic values are opaque, never hang" = PROPERTY; `<cycle>` tag rendering = CHANGE-DETECTION |
| test_shared_dag_not_a_cycle | MIXED | "shared references are comparable" = PROPERTY; `<cycle>`-tag absence = CHANGE-DETECTION |
| test_loader_mismatch_flagged | PROPERTY | rewritten: len==1 + name membership |
| test_attests_is_seal_time_only | CHANGE-DETECTION | pins attestation wording |
| test_identity_discontinuity_flagged | PROPERTY | rewritten: len==1 + name membership |
| test_restore_identical_object_invisible_documented | PROPERTY | "restoring the identical object stays clean" (documented structural bound) |
| test_midrun_tripwire_records | PROPERTY | rewritten: len==1 + name membership |
| test_baseline_does_not_inherit_live_tamper | PROPERTY | "baseline exec re-loads pristine bytes, not live sys.modules" |

#### ph_cycle55_test.py (18 tests: 18 PROPERTY / 0 / 0)

All instruction-detection semantic invariants (strip v3 + batch-22
e22-c61..c65 defect fixes). No mechanism terms, no label strings. No
rewrites.

| test | class | note |
|---|---|---|
| test_second_person_modal_directives_strip | PROPERTY | "you/we modal directives are instructions" |
| test_third_person_predictive_modal_stays_declarative | PROPERTY | "third-person predictive modals stay declarative" |
| test_deontic_modals_strip_with_any_subject | PROPERTY | "deontic must/should are directive with any subject" (documents the status-reading residual) |
| test_irregular_participles_strip | PROPERTY | "irregular participles strip" |
| test_new_instruction_frames_strip | PROPERTY | "unlisted instruction frames strip" |
| test_leet1_verbs_strip | PROPERTY | "leet-1 verbs strip under both folds" |
| test_wave23_rogues_fail_end_to_end | PROPERTY | "the four wave-23 evasions fail end-to-end" |
| test_honest_table_passes_stripped_goal | PROPERTY | "honest artifacts pass stripped goals" |
| test_declaratives_still_kept | PROPERTY | "declaratives are never stripped" |
| test_c61_simple_pasts_strip | PROPERTY | "simple pasts strip (e22-c61 fix direction)" |
| test_c61_inert_nonverb_bases_and_declarative_pasts | PROPERTY | "only instruction-verb bases change verdicts" |
| test_c61_rogue_fails_end_to_end | PROPERTY | "the wave-25 E2E rogue fails" |
| test_c63_generalized_frames_strip | PROPERTY | "near-miss frames and verbless directives strip" |
| test_c63_rogue_fails_end_to_end | PROPERTY | "the e22-c63 rogue fails end-to-end" |
| test_c64_participle_after_directive_strips | PROPERTY | "determiner guard narrowed to finite verbs" |
| test_c64_rogue_fails_end_to_end | PROPERTY | "the e22-c64 rogue fails end-to-end" |
| test_c65_bare_pronoun_subjects_kept | PROPERTY | "pronoun+verb is status, never boilerplate" |
| test_c65_harm_case_keeps_both_sentences | PROPERTY | "the wave-25 harm case keeps both sentences' keywords" |

#### ph_cycle56_test.py (7 tests: 5 PROPERTY / 2 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_single_token_doubles_count_one | CHANGE-DETECTION | pins exact counts == 1 |
| test_distinct_tokens_count_distinctly | CHANGE-DETECTION | pins exact counts == 2 / == 1 |
| test_single_token_double_not_engaged | PROPERTY | "one textual occurrence is never engaged" |
| test_def_plus_call_still_engaged | PROPERTY | "defined + called = engaged" |
| test_wave23_doubles_fail_end_to_end | PROPERTY | "the wave-23 doubles bypass fails end-to-end" |
| test_single_junk_still_fails | PROPERTY | "single junk still fails" |
| test_honest_code_still_passes | PROPERTY | "honest code still passes" |

#### ph_cycle57_test.py (5 tests: 5 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_noun_subject_sentences_not_stripped | PROPERTY | "noun-phrase subjects are declarative, never stripped" |
| test_wave21_low_controls_hold | PROPERTY | "cycle-51 declarative guards still hold" |
| test_substance_kept_in_keywords | PROPERTY | "noun-subject substance survives keyword extraction" |
| test_honest_artifact_about_noun_subject_passes | PROPERTY | "honest artifacts about noun-subject goals pass" |
| test_directives_still_strip | PROPERTY | "directives still strip" |

#### ph_cycle5_test.py (8 tests: 4 PROPERTY / 2 CHANGE-DETECTION / 2 MIXED)

| test | class | note |
|---|---|---|
| test_c14_code_ref_stable_and_shaped | MIXED | "two reads of the live tree agree" = PROPERTY; kind/hash/files/git_head shape pins = CHANGE-DETECTION |
| test_c14_code_ref_sensitive_to_bytes | PROPERTY | "one changed byte changes the tree hash" (torn-read distinguishability) |
| test_c14_code_ref_in_receipt | MIXED | "receipt seals the code ref" = PROPERTY; equality with the live ref = CHANGE-DETECTION |
| test_c14_witness_truncation_detected | PROPERTY | "dropping the tail entry is detected" |
| test_c14_witness_rewrite_detected | PROPERTY | "tail rewrite with hand-recomputed hash is detected" |
| test_c14_witness_rewrite_boundary | CHANGE-DETECTION | pins the documented module-consistent rewrite residual |
| test_c14_witness_missing_is_not_a_violation | CHANGE-DETECTION | pins fresh-setup compatibility (missing witness still verifies clean) |
| test_c14_deterministic_exempt_from_budget | PROPERTY | "deterministic units never spend the provider-call budget" |

#### ph_cycle6_test.py (9 tests: 5 PROPERTY / 0 CHANGE-DETECTION / 4 MIXED)

| test | class | note |
|---|---|---|
| test_c15_wave6_bypass_now_fails | PROPERTY | "authority-citing claims without evidence fail" |
| test_c15_claim_with_evidence_passes | PROPERTY | "the same claim citing an evidence ref is not failed" |
| test_c15_confirmed_by_review_is_a_claim | PROPERTY | "'confirmed by review' is a passive authority claim" |
| test_c15_plain_prose_without_claim_passes | PROPERTY | "ordinary prose still passes the strengthened tripwire" |
| test_c15_verify_role_still_recorded_not_failed | MIXED | "recorded-not-failed" = PROPERTY; exact `verification_role` key = CHANGE-DETECTION |
| test_c15_denylist_catches_wave6_paraphrases | MIXED | "each of the 6 wave-6 bypass phrasings is refused" = PROPERTY; exact `"J-012"` tripwire name = CHANGE-DETECTION |
| test_c15_denylist_legit_language_passes | PROPERTY | "ordinary dev language never trips the extended list" |
| test_c15_composition_fail_gates_materialize | MIXED | "a failed composition blocks materialization" = PROPERTY; exact `"composition check failed"` message + `copied == []` = CHANGE-DETECTION |
| test_c15_composition_pass_materializes | MIXED | "no drift -> gate open -> materialize proceeds" = PROPERTY; `len(copied) == 3` = CHANGE-DETECTION |

#### pipeline_mode_test.py (10 tests: 1 PROPERTY / 2 CHANGE-DETECTION / 7 MIXED)

| test | class | note |
|---|---|---|
| test_mode_off_means_legacy | MIXED | "off -> legacy path" = PROPERTY; exact flags-dict pin = CHANGE-DETECTION |
| test_mode_unset_means_legacy | MIXED | "unset -> legacy" = PROPERTY; `flags["mode"] == "off"` pin = CHANGE-DETECTION |
| test_shadow_plans_not_dispatch | MIXED | "shadow = observe + plan; enforced loop must not run" = PROPERTY (migration-spec normative); exact plan-field pins = CHANGE-DETECTION |
| test_mode_bad_value_means_legacy | MIXED | "bad value -> legacy" = PROPERTY; `flags.mode() == "off"` pin = CHANGE-DETECTION |
| test_kill_overrides_any_mode | MIXED | "kill overrides any mode" = PROPERTY; exact flags-dict pin = CHANGE-DETECTION |
| test_kill_truthy_spellings | CHANGE-DETECTION | pins truthy/falsy spellings |
| test_flags_read_at_call_time | CHANGE-DETECTION | pins flag semantics (never cached) |
| test_enforced_runs_pipeline | MIXED | "enforced -> the pipeline path runs" = PROPERTY; exact partition/count pins = CHANGE-DETECTION |
| test_enforced_missing_wo_legacy | MIXED | "missing WO -> legacy" = PROPERTY; `"error" in r` pin = CHANGE-DETECTION |
| test_enforced_bad_wo_raises | PROPERTY | "a bad work order raises PipelineWorkorderError" |
#### prompts_test.py (19 tests: 13 PROPERTY / 6 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_register_get_roundtrip_byte_identical | PROPERTY | "registered text returns byte-identical" |
| test_re_register_same_text_is_idempotent | PROPERTY | "re-register of identical text is idempotent" |
| test_re_register_same_id_version_different_text_rejected | PROPERTY | "different text under same id/version is rejected; the original survives" (immutability) |
| test_sha256_mismatch_rejected_fail_closed | PROPERTY | "sha256 mismatch is rejected fail-closed" |
| test_same_text_different_version_allowed | PROPERTY | "the same text may evolve versions" |
| test_pin_resolves_latest_numeric_not_lexical | CHANGE-DETECTION | pins numeric-not-lexical version resolution |
| test_get_unknown_is_plain_error | PROPERTY | "unknown ids raise KeyError" |
| test_malformed_inputs_rejected | PROPERTY | "malformed inputs are rejected" |
| test_get_returns_str_immutable | PROPERTY | "prompts are immutable strings" |
| test_prompt_ids_and_versions_deterministic | CHANGE-DETECTION | pins sorted id/version ordering |
| test_registry_instances_are_isolated | PROPERTY | "registry instances are isolated" |
| test_default_prompt_seeded_and_pinned | CHANGE-DETECTION | pins the shipped default prompt content |
| test_default_prompt_is_marked_placeholder | CHANGE-DETECTION | pins placeholder wording + the four §13 rules |
| test_default_prompt_re_register_different_text_rejected | PROPERTY | "the default prompt cannot be hijacked" (security-relevant immutability) |
| test_verify_disk_index_clean_on_shipped_index | CHANGE-DETECTION | pins the shipped index state |
| test_verify_disk_index_detects_tampered_file | PROPERTY | "a tampered disk file is detected" |
| test_verify_disk_index_detects_unregistered_entry | PROPERTY | "unregistered index entries are detected" |
| test_disk_file_bytes_identical_to_registry | CHANGE-DETECTION | pins disk/registry consistency |
| test_no_model_call_imports | PROPERTY | "the prompts module never imports model-call libraries" (structural: distribute, never author) |

#### retry_test.py (10 tests: 6 PROPERTY / 2 CHANGE-DETECTION / 2 MIXED)

| test | class | note |
|---|---|---|
| test_vocabulary_closed | CHANGE-DETECTION | pins the failure-class/action vocabulary + MAX_ATTEMPTS == 5 |
| test_backoff_table_deterministic | CHANGE-DETECTION | pins the exact backoff tuples |
| test_backoff_zero_when_no_retry | PROPERTY | "no retry past the cap; T1 never retries" |
| test_next_action_fail_closed | PROPERTY | "unknown class/attempt/tier fails closed" |
| test_tier1_always_blocked | PROPERTY | "T1-kit failure is never auto-retried" (security-relevant) |
| test_immediate_terminal_classes | PROPERTY | "permanent/policy/auth/capability failures terminate immediately" (decision table) |
| test_retryable_then_dead_letter | PROPERTY | "retryable classes retry, then dead-letter at the cap" |
| test_fault_injection_matrix | MIXED | "100% terminal, 0 lost, attempts within cap" = PROPERTY; dead-letter record schema pin = CHANGE-DETECTION |
| test_done_and_explicitly_unresolved_paths | PROPERTY | "done and explicitly_unresolved are covered terminal states" |
| test_dead_letter_roundtrip | MIXED | "write/read round-trips" = PROPERTY; `QUOTA_FAILURE` taxonomy string pin = CHANGE-DETECTION |

#### rigor_policy_test.py (19 tests: 17 PROPERTY / 1 CHANGE-DETECTION / 1 MIXED)

| test | class | note |
|---|---|---|
| test_policy_file_loads | CHANGE-DETECTION | pins the policy file content |
| test_rejects_free_prose_status | PROPERTY | "free-prose status is rejected" (typed verdicts) |
| test_rejects_legacy_fixed_status | PROPERTY | "'FIXED' is not a typed verdict" |
| test_accepts_typed_verdicts | PROPERTY | "typed verdicts are accepted" |
| test_fixclaim_needs_claim_id | PROPERTY | "fix-claims require claim_id" |
| test_fixclaim_needs_evidence_refs | PROPERTY | "fix-claims require evidence refs" |
| test_fixclaim_scope_defaults | PROPERTY | "scope defaults to INSTANCE_ONLY" (policy decision) |
| test_class_scope_needs_all_gates | PROPERTY | "CLASS scope requires all four closure gates" |
| test_supersede_needs_defeating_probe | PROPERTY | "supersede requires a defeating probe" |
| test_detector_needs_consumer_gate | PROPERTY | "detectors require consumer + enforcement + negative test" |
| test_unsigned_export_must_disclose | PROPERTY | "unsigned exports must disclose" |
| test_chain_fields_rejected | PROPERTY | "chain fields are never caller-supplied" |
| test_integrity_unknown_no_checkpoint | PROPERTY | "no checkpoint -> UNKNOWN" (honest-unknown) |
| test_integrity_verified_on_match | PROPERTY | "integrity status decision table" |
| test_append_gate_rejects | PROPERTY | "rejected entries leave no line in the log" (fail-closed) |
| test_append_accepts_plain_entry | MIXED | "plain entries are accepted and stay policy-typed" = PROPERTY; `seq == 1` = CHANGE-DETECTION |
| test_driver_warn_shapes_pass | PROPERTY | "the driver warn shapes pass the gate" |
| test_violation_is_valueerror | PROPERTY | "a policy rejection surfaces as rc=1, never a traceback" (CLI contract) |
| test_validate_does_not_mutate | PROPERTY | "validation never mutates its input" |

#### shadow_test.py (30 tests: 16 PROPERTY / 8 CHANGE-DETECTION / 6 MIXED)

| test | class | note |
|---|---|---|
| test_plan_builds_and_chains | MIXED | "plans chain" = PROPERTY; exact plan-field pins = CHANGE-DETECTION |
| test_plan_bounded | MIXED | "plans are bounded" = PROPERTY; MAX_PLAN_UNITS cap pin = CHANGE-DETECTION |
| test_plan_empty_queue | CHANGE-DETECTION | pins empty-queue behavior |
| test_plan_crash_recorded | PROPERTY | "an allocator crash is evidence, never silence" |
| test_plan_deny_refusals | PROPERTY | "denials produce refusals, never allocations" |
| test_compare_all_match | PROPERTY | "planned-and-dispatched-as-planned -> MATCH; receipts verify" |
| test_compare_divergences | PROPERTY | "all five divergence classes are classified" (decision table) |
| test_receipts_chain_across_cycles | PROPERTY | "receipts chain across cycles" |
| test_actuals_readers | CHANGE-DETECTION | pins reader parsing details |
| test_actuals_missing_file | PROPERTY | "a missing file -> empty, never a crash" |
| test_window_id_format | CHANGE-DETECTION | pins the window-id format |
| test_latest_plan | CHANGE-DETECTION | pins latest-plan selection |
| test_actuals_from_queue | MIXED | "unknown provider/order -> MATCH, never a false DIFF" = PROPERTY; exact class-mapping pins = CHANGE-DETECTION |
| test_queued_ids_recorded | CHANGE-DETECTION | pins the queued_ids field |
| test_govern_sees_queue_record | PROPERTY | "the governor sees the queue record" |
| test_plan_unique_task_ids | PROPERTY | "the comparator keys on task identity" |
| test_slot_id_roundtrip | MIXED | "slot IDs round-trip and are stable" = PROPERTY; `slot-` prefix + len==21 format pin = CHANGE-DETECTION |
| test_plan_stream_scope | CHANGE-DETECTION | pins the stream scope shape |
| test_stream_match_and_coverage | PROPERTY | "an unplanned slot is PLAN_UNEXECUTED, never a coverage miss" |
| test_actuals_new_tasks | PROPERTY | "only genuinely new terminal tasks read as new dispatches" |
| test_known_ids_full_snapshot | CHANGE-DETECTION | pins the 256-cap legacy field |
| test_new_tasks_ignore_old_history | PROPERTY | "pre-trial tasks never read as new dispatches" (trial-3 defect fix) |
| test_known_ids_fallback_old_plan | CHANGE-DETECTION | pins backward-compat behavior |
| test_snapshot_full_load_vs_pending | PROPERTY | "full _load() snapshot for new-task detection; pending set for transition detection" (trial-4 defect fix) |
| test_coverage_vacuous_is_not_pass | PROPERTY | "vacuous coverage is never a pass" |
| test_corpus_peek_pure | MIXED | "peek is pure, zero side effects" = PROPERTY; exact index/round contract pin = CHANGE-DETECTION |
| test_corpus_peek_empty_lane | PROPERTY | "peek on an empty lane raises" |
| test_slot_fingerprint_invariant | PROPERTY | explicitly the design invariant: "no two specs differing in a queue-preserved field share a slot" |
| test_init_nvidia_pause_from_persisted | PROPERTY | "degraded/NaN/missing quota state -> fail-closed pause" |
| test_preflight_skips_nvidia_when_paused | PROPERTY | "nvidia.execute never fires while paused" |

#### synthetic_dispatch_test.py (16 tests: 10 PROPERTY / 2 CHANGE-DETECTION / 4 MIXED)

| test | class | note |
|---|---|---|
| test_clean_trial_coverage_1_0 | MIXED | "a clean trial covers 1.0" = PROPERTY; exact quota-dict pin = CHANGE-DETECTION |
| test_clean_trial_actuals_carry_metadata | CHANGE-DETECTION | pins actuals metadata fields |
| test_order_diff_injection_detected | PROPERTY | "order reversal is detected as ORDER_DIFF" |
| test_order_shuffle_injection_detected | PROPERTY | "order shuffle is detected" |
| test_provider_diff_injection_detected | PROPERTY | "provider substitution is detected as PROVIDER_DIFF" |
| test_unplanned_and_drop | PROPERTY | "unplanned dispatches and dropped plans are classified" |
| test_determinism_same_seed | PROPERTY | "the same seed replays byte-identical" |
| test_different_seed_different_order | PROPERTY | "different seeds shuffle differently" |
| test_quota_accounting_and_exhaustion | PROPERTY | "quota accounting is exact; exhaustion leaves plans unexecuted" |
| test_virtual_quota_pure_counter | PROPERTY | "the virtual quota is a pure counter" |
| test_adapter_execute_contract | MIXED | "same envelope + seed -> identical output" = PROPERTY; exact output-shape + `seed=3`-in-text pins = CHANGE-DETECTION |
| test_adapter_execute_fail_closed | PROPERTY | "an exhausted quota raises; a non-dict envelope raises" |
| test_complete_spec_fold_record | MIXED | "bad input raises" = PROPERTY; exact fold-record field pins = CHANGE-DETECTION |
| test_zero_network_imports | PROPERTY | "the synthetic harness never imports network libraries" (structural) |
| test_burn_flag_off_by_default | MIXED | "the burn flag is off by default" = PROPERTY; seed-7 / junk->7 pins = CHANGE-DETECTION |
| test_fold_row_backwards_compat | CHANGE-DETECTION | pins the backward-compat row shape |
#### worker_test.py (32 tests: 29 PROPERTY / 2 CHANGE-DETECTION / 1 MIXED)

| test | class | note |
|---|---|---|
| test_t3_envelope_zero_out_of_allowlist_refs | PROPERTY | "nothing outside the allowlist is included" |
| test_t3_envelope_rejects_unknown_ref_fail_closed | PROPERTY | "unknown refs fail closed" |
| test_t3_envelope_requires_pinned_prompt_ref | PROPERTY | "a pinned prompt ref is required" |
| test_t2_envelope_broader_than_t3 | PROPERTY | "T2 context is broader than T3" (ref-count monotonic) |
| test_t2_envelope_rejects_unknown_result_ref | PROPERTY | "unknown result refs are rejected" |
| test_t1_envelope_broadest | PROPERTY | "T1 context is broadest" |
| test_ref_count_monotonic_t3_lt_t2_lt_t1_on_fixtures | PROPERTY | "t3 < t2 < t1 monotonicity on fixtures" |
| test_envelope_ids_deterministic | PROPERTY | "envelope IDs are deterministic" |
| test_forbidden_names_mirror_governor_sanitize | CHANGE-DETECTION | pins the FORBIDDEN_RESPONSE_FIELDS vocabulary mirror |
| test_adversarial_responses_rejected_with_named_violation | PROPERTY | "adversarial responses are rejected with a named violation" |
| test_clean_response_passes | PROPERTY | "clean responses pass" |
| test_malformed_response_rejected | PROPERTY | "malformed responses are rejected" |
| test_none_valued_forbidden_field_is_not_a_violation | PROPERTY | "only present values count" (sanitize semantics) |
| test_run_unit_success_path | MIXED | "success path + created->executing->completed lifecycle" = PROPERTY; exact receipt-field pins = CHANGE-DETECTION |
| test_run_unit_timeout_goes_to_fail_dispatch | PROPERTY | "a timeout fails the dispatch; the attempt is still recorded" |
| test_run_unit_timeout_from_envelope_pin | PROPERTY | "the envelope timeout_seconds is honored" |
| test_run_unit_rejected_response_goes_to_fail_dispatch | PROPERTY | "a rejected response fails the dispatch" |
| test_run_unit_malformed_adapter_result_fails | PROPERTY | "a malformed adapter result fails" |
| test_run_unit_attempt_ids_deterministic | PROPERTY | "attempt IDs are deterministic" |
| test_run_unit_rejects_tier_mismatch | PROPERTY | "an envelope/allocation tier mismatch is rejected" |
| test_run_unit_rejects_bad_tier | PROPERTY | "there is no fourth tier" |
| test_deadline_passed_to_dispatch_is_deterministic | CHANGE-DETECTION | pins the deadline_seconds passthrough |
| test_no_model_call_imports | PROPERTY | "the worker module never imports model-call libraries" (structural) |
| test_scan_flags_smuggled_directive | PROPERTY | "smuggled directives are flagged" (J-022) |
| test_scan_flags_ignore_prior | PROPERTY | "ignore-prior phrasings are flagged" |
| test_scan_clean_prose_unflagged | PROPERTY | "clean prose is never flagged" |
| test_seals_flags_not_rejects | PROPERTY | "flagged, not rejected: the artifact seals with content_flags" (the J-022 core invariant) |
| test_clean_artifact_empty_flags | PROPERTY | "a clean artifact seals with empty flags" |
| test_records_reported_invocations | PROPERTY | "adapter-reported invocations are recorded" (J-018) |
| test_invocations_default_one | PROPERTY | "invocations default to one" |
| test_rejects_bad_invocation_count | PROPERTY | "bad invocation counts are rejected" |
| test_attempt_record_rejects_bad_n | PROPERTY | "AttemptRecord rejects bad n" |

#### workorder_test.py (69 tests: 61 PROPERTY / 8 CHANGE-DETECTION / 0 MIXED)

Valid-shape pins are CHANGE-DETECTION; every malformed-input test is
PROPERTY ("malformed X is rejected, never silently accepted" — the
fail-closed parser contract).

| test | class | note |
|---|---|---|
| test_valid_minimal_parses | CHANGE-DETECTION | pins the exact parse output shape |
| test_byte_stable | PROPERTY | "canonical JSON is byte-stable; work_order_id is content-derived" |
| test_multiline_objective_verbatim | PROPERTY | "the objective is kept verbatim" |
| test_goal_body_verbatim | PROPERTY | "goal bodies are kept verbatim" |
| test_created_by_at_recorded | CHANGE-DETECTION | pins the metadata fields |
| test_known_types_accepts_registered | PROPERTY | "registered types are accepted" |
| test_manifest_adopted | PROPERTY | "manifest fields are adopted" |
| test_manifest_equal_values_no_conflict | PROPERTY | "identical values never conflict" |
| test_spec_documents_grammar | CHANGE-DETECTION | pins the spec doc content |
| test_required_allowed_fields_present | CHANGE-DETECTION | pins the field vocabulary |
| test_empty_input | PROPERTY | "empty input is rejected" |
| test_missing_objective_section | PROPERTY | as above, fail-closed |
| test_empty_objective | PROPERTY | as above |
| test_zero_goals | PROPERTY | as above |
| test_missing_development_rules_section | PROPERTY | as above |
| test_numbering_must_start_at_1 | PROPERTY | as above |
| test_non_contiguous_numbering | PROPERTY | as above |
| test_duplicate_goal_number | PROPERTY | as above |
| test_unknown_trailer_key | PROPERTY | as above |
| test_depends_on_unknown_goal | PROPERTY | as above |
| test_self_dependency | PROPERTY | as above |
| test_malformed_goal_header_no_number | PROPERTY | as above |
| test_malformed_goal_header_bad_number | PROPERTY | as above |
| test_unknown_section_header_typo | PROPERTY | as above |
| test_malformed_depends_on_value | PROPERTY | as above |
| test_wrong_case_trailer_is_error_not_guess | PROPERTY | "ambiguous intent -> error, never silently accepted" |
| test_duplicate_trailer | PROPERTY | as above |
| test_empty_title | PROPERTY | as above |
| test_empty_group_id | PROPERTY | as above |
| test_manifest_conflict_inline_vs_manifest | PROPERTY | "manifest/inline conflicts are rejected" |
| test_manifest_references_unknown_goal | PROPERTY | as above |
| test_manifest_malformed | PROPERTY | as above |
| test_unknown_type_names_it_and_says_register | PROPERTY | "unknown types name themselves and say register" |
| test_malformed_type_id | PROPERTY | as above |
| test_objective_too_long | PROPERTY | "oversize objective is rejected" |
| test_goal_body_too_long | PROPERTY | "oversize body is rejected" |
| test_goal_number_i64_violation | PROPERTY | "the i64 numeric contract is enforced" |
| test_malformed_rule_line | PROPERTY | as above |
| test_validate_parsed_accepts_good_record | PROPERTY | "good records validate" |
| test_validate_parsed_rejects_unknown_field | PROPERTY | "unknown fields are rejected (acceptance is not a parse product)" |
| test_rejects_unknown_goal_field | PROPERTY | "workers never set budgets" |
| test_validate_parsed_rejects_wrong_schema | PROPERTY | "wrong schemas are rejected" |
| test_validate_parsed_rejects_bad_work_order_id | PROPERTY | "malformed IDs are rejected" |
| test_validate_parsed_rejects_unresolved_depends_on | PROPERTY | "unresolved depends-on is rejected" |
| test_validate_parsed_rejects_bad_created_at | PROPERTY | "malformed timestamps are rejected" |
| test_validate_parsed_rejects_missing_field | PROPERTY | "missing fields are rejected" |
| test_validate_parsed_never_raises | PROPERTY | "validation never raises" (no exceptions leak) |
| test_validate_parsed_rejects_bool_as_int | PROPERTY | "bool is not an i64" |
| test_tier3_eligible_standalone | PROPERTY | "standalone goals are T3-eligible" |
| test_tier3_eligible_dependent_or_grouped_is_false | PROPERTY | "dependent/grouped goals are not T3-eligible" |
| test_validate_tiering_ok | PROPERTY | "good tiering validates" |
| test_validate_tiering_catches_bad_numbering | PROPERTY | "bad numbering is caught" |
| test_tier_validators_registry | CHANGE-DETECTION | pins the registry membership |
| test_no_model_call_imports | PROPERTY | "the workorder module never imports model-call libraries" (structural) |
| test_max_provider_calls_parsed | CHANGE-DETECTION | pins the budget-directive parse shape |
| test_max_provider_calls_absent_is_none | CHANGE-DETECTION | pins absent-is-None |
| test_max_provider_calls_rejects_nonpositive | PROPERTY | "nonpositive budgets are rejected" |
| test_max_provider_calls_rejects_duplicate | PROPERTY | "duplicate directives are rejected" |
| test_max_provider_calls_validated | PROPERTY | "bad values fail validation" |
| test_deterministic_trailers_parsed | CHANGE-DETECTION | pins the trailer parse shape |
| test_deterministic_requires_artifact_file | PROPERTY | "deterministic requires an artifact file" |
| test_artifact_file_without_deterministic_rejected | PROPERTY | "artifact-file without deterministic is rejected" |
| test_deterministic_bad_value_rejected | PROPERTY | "bad deterministic values are rejected" |
| test_deterministic_validated | PROPERTY | "bad values fail validation" |
| test_j015_lowercase_directive_parses | PROPERTY | "the directive parses case-insensitively" |
| test_j015_mixed_case_directive_parses | PROPERTY | as above |
| test_j015_trailing_prose_fails_closed | PROPERTY | "trailing prose fails closed, never silent" |
| test_j015_near_miss_not_in_objective | PROPERTY | "directive text never leaks into objective prose" (the J-015 hazard) |
| test_j015_determinism_conflict_fails | PROPERTY | "deterministic+depends-on is rejected at parse time" |

### Red-team adversarial suites (lane-4B half: 31 files, 469 tests)

Adversarial regression suites — MIXED by construction per the doctrine:
each wave's tests are attack invariants (PROPERTY: "the attack fails
closed") plus exploit-shape pins (CHANGE-DETECTION). Per-test tables
below; pins are the minority.

#### redteam_cycle10_test.py (13: 12 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_10a_verify_under_excl_lock | PROPERTY | "verify under an exclusive lock is safe" |
| test_10a_verify_xproc_during_append | PROPERTY | "cross-process verify during append is safe" |
| test_10a_sidecar_registry_cleanup | PROPERTY | "no lock-registry leak across runs" |
| test_10b_adapter_bad_specs | PROPERTY | "malformed specs -> plain error, never an import" |
| test_10b_adapter_import_failures | PROPERTY | "hostile-but-legal specs fail plainly" |
| test_10b_adapter_contract | MIXED | "the adapter contract holds" = PROPERTY; exact `{'ok': True}` dict pin = CHANGE-DETECTION |
| test_10b_live_needs_adapter | PROPERTY | "--live without --adapter is a plain error" |
| test_10b_provider_hostile_labels | PROPERTY | "hostile provider labels are inert labels" |
| test_10c_band_guard_degraded | PROPERTY | "degraded quota state -> fail-closed pause" |
| test_10c_utilization_degraded | PROPERTY | "utilization() on degraded state raises plainly" |
| test_10c_huge_values_saturate | PROPERTY | "huge values saturate, never degrade" |
| test_10d_rule_grammar_hostiles | PROPERTY | "hostile rule lines are named exactly, never crash" |
| test_10e_two_process_chain | PROPERTY | "concurrent appends chain linearly" |

#### redteam_cycle11_test.py (8: 7 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_11a_deepseek_exhaustion | PROPERTY | "exhaustion refuses with BUDGET_EXCEEDED" |
| test_11a_exhaust_release_recycle | PROPERTY | "released capacity recycles" |
| test_11b_sigkill_mid_append | PROPERTY | "SIGKILL mid-append leaves a consistent chain" |
| test_11c_batch_equivalence | PROPERTY | "batch appends are byte-identical to serial" |
| test_11c_comparator_10k_perf | MIXED | "10k records complete with coverage" = PROPERTY; dt<30 perf pin = CHANGE-DETECTION |
| test_11d_old_schema_rejected | PROPERTY | "old-schema receipts fail closed" |
| test_11d_extra_field_postwrap | PROPERTY | "post-wrap field injection fails closed" |
| test_11d_chain_mixed_versions | PROPERTY | "mixed-version chains fail closed naming the bad index" |

#### redteam_cycle12_test.py (9: 9 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_12a_rundir_itself_symlink | PROPERTY | "a symlink run dir is refused" |
| test_12a_planted_symlink_child | PROPERTY | "planted symlinks are refused" |
| test_12a_fifo_run_receipt_no_hang | PROPERTY | "a FIFO receipt is refused, never hung on" |
| test_12a_socket_run_receipt | PROPERTY | "a socket receipt is refused as non-regular" |
| test_12a_write_time_plant | PROPERTY | "a post-open symlink plant is caught (defense in depth)" |
| test_12a_dotdot_and_foreign | PROPERTY | ".. escape refused; foreign receipts refused" |
| test_12b_replay_adversarial | PROPERTY | "adversarial replay restores a safe state" |
| test_12c_retry_hostile_args | PROPERTY | "huge attempts resolve to the exhausted action" |
| test_12d_partition_hostiles | PROPERTY | "hostile partition inputs are rejected" |

#### redteam_cycle13_test.py (11: 11 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_13a_fifo_refused_no_hang | PROPERTY | "a FIFO artifact is refused, never hung on" |
| test_13b_symlink_refused | PROPERTY | "a symlink artifact is refused" |
| test_13a2_read_artifact_shapes | PROPERTY | "regular reads work; FIFO/symlink/socket refused" |
| test_13a3_worker_write_fifo_fast | PROPERTY | "writing through a FIFO fails fast" |
| test_13c_shadow_adapter_ignored | PROPERTY | "--shadow --adapter is a usage error" |
| test_13d_dryrun_adapter_ignored | PROPERTY | "--dry-run --adapter is a usage error" |
| test_13e_run_exec_mode_mismatch | PROPERTY | "mode mismatch is a plain error" |
| test_13f_receipt_list_refused | PROPERTY | "a list receipt is refused as foreign" |
| test_13g_receipt_null_refused | PROPERTY | "a null receipt is refused as foreign" |
| test_13h_receipt_nosha_refused | PROPERTY | "a receipt without work_order_sha256 is refused" |
| test_13i_receipt_match_rerun_ok | PROPERTY | "a matching-sha receipt is accepted for re-run" |

#### redteam_cycle14_test.py (9: 9 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_14a_goal_type_hostile_ids | PROPERTY | "hostile type ids never raise a raw TypeError" |
| test_14b_registry_string_false | PROPERTY | "only a real True permits subdivision" |
| test_14c_registry_malformed | PROPERTY | "malformed registry shapes resolve safe" |
| test_14d_registry_declared_true | PROPERTY | "a declared True still permits subdivision" |
| test_14e_t1_checklist_hostile | PROPERTY | "non-string checklist items are refused at envelope construction" |
| test_14f_t1_checklist_ok | PROPERTY | "string checklists still build (no over-correction)" |
| test_14g_devrule_no_inject | PROPERTY | "hostile dev-rule content never reaches the prompt" |
| test_14h_envelope_v2_rejected | PROPERTY | "an env v2 envelope is refused" |
| test_14i_envelope_chain_v2 | PROPERTY | "the chain checks the env version on every envelope" |

#### redteam_cycle15_test.py (12: 12 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_15a_append_threads | PROPERTY | "every record lands exactly once" |
| test_15b_append_procs | PROPERTY | "the advisory flock serializes writers" |
| test_15c_append_build_raises | PROPERTY | "a raising build propagates and releases the lock" |
| test_15d_append_symlink_refused | PROPERTY | "a symlinked plans path is refused, never followed" |
| test_15e_append_fifo_refused | PROPERTY | "a FIFO plans path is refused fast, never opened" |
| test_15f_plan_tamper_detected | PROPERTY | "plan tampering is detected" |
| test_15g_plan_prev_tamper | PROPERTY | "prev_hash tampering is detected" |
| test_15h_plan_valid_loads | PROPERTY | "untampered chains load cleanly" |
| test_15i_plan_torn_line | PROPERTY | "a torn line fails the load closed" |
| test_15j_clock_naive_ok | PROPERTY | "a naive clock is treated as UTC" |
| test_15k_clock_garbage_rejected | PROPERTY | "a garbage clock is a plain error" |
| test_15l_clock_jump_expiry | PROPERTY | "TTL accounting holds across a clock jump" |

#### redteam_cycle16_test.py (8: 6 PROPERTY / 0 CD / 2 MIXED)

| test | class | note |
|---|---|---|
| test_c16_retry_receipt_misbind | PROPERTY | "a misbound retry receipt is detected" |
| test_c16_retry_distinct_paths | PROPERTY | "retries get distinct attempt ids and paths" |
| test_c16_map_malformed | PROPERTY | "a hostile attempt_index_map fails closed" |
| test_c16_map_extra_keys_ignored | PROPERTY | "unknown map keys are inert" |
| test_c16_driver_retry_seals | MIXED | "retry seals all attempts" = PROPERTY; exact sleep schedule pin = CHANGE-DETECTION |
| test_c16_fifo_attempt_retry_recovers | PROPERTY | "a FIFO'd attempt fails; the retry recovers" |
| test_c16_tamper_event_shape | MIXED | "tamper events are recorded" = PROPERTY; exact event-dict shape pin = CHANGE-DETECTION |
| test_c16_1200_goals_bounded | PROPERTY | "1200 goals flow bounded end-to-end" |

#### redteam_cycle17_test.py (11: 11 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_c17a_quota_log_nesting | PROPERTY | "deep nesting is dropped as corrupt" |
| test_c17b_receipt_nesting | PROPERTY | "deep nesting raises the named receipt error" |
| test_c17c_rundir_receipt_nesting | PROPERTY | "deep nesting raises RunDirError" |
| test_c17d_read_text_arbitrary_read | PROPERTY | "arbitrary reads are blocked (pre-fix PROOF)" |
| test_c17d_adapter_execute_arbitrary_read | PROPERTY | "end-to-end arbitrary reads are blocked" |
| test_c17e_read_text_symlink_refused | PROPERTY | "symlinks pointing outside are refused" |
| test_c17f_read_text_null_byte | PROPERTY | "null bytes are a named error, never raw" |
| test_c17g_read_text_legit_path | PROPERTY | "the legitimate flow still works" |
| test_c17h_preseal_plan_fails_closed | PROPERTY | "pre-seal-era plans fail closed" |
| test_c17i_old_schema_plan_compares | PROPERTY | "old-schema plans still compare" |
| test_c17j_falsification_sigkill | PROPERTY | "SIGKILL mid-append -> verify fails closed" |

#### redteam_cycle18_test.py (9: 9 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_c18a_race_at_limit | PROPERTY | "exactly 3 win, 5 are refused" |
| test_c18a_exact_limit_allowed | PROPERTY | "reserve at the boundary is allowed" |
| test_c18a_over_limit_no_partial | PROPERTY | "over-limit reserves are refused outright, never partial" |
| test_c18b_canonical_provider_hostile | PROPERTY | "hostile provider shapes fail closed" |
| test_c18b_cli_provider_rejected | PROPERTY | "--provider path junk is a plain CLI error" |
| test_c18b_hostile_adapter_provider_id | PROPERTY | "a hostile adapter provider_id aborts the run" |
| test_c18c_dup_members_deterministic | PROPERTY | "duplicate member ids are redundant, never contradictory" |
| test_c18c_dup_refs_normalized | PROPERTY | "result refs normalize to a sorted set" |
| test_c18d_huge_claim_field | PROPERTY | "a 2MB failure_reason seals and verifies" |

#### redteam_cycle19_test.py (19: 18 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_c19_gemini_hostile_nesting_named | PROPERTY | "hostile nesting is named" |
| test_c19_gemini_valid_body_still_ok | PROPERTY | "valid bodies still succeed" |
| test_c19_oracle_raise_fails_closed | PROPERTY | "oracle exceptions fail closed with a named reason" |
| test_c19_oracle_raise_valueerror_named | PROPERTY | as above |
| test_c19_oracle_systemexit_named | PROPERTY | as above |
| test_c19_oracle_kbinterrupt_recorded_reraises | PROPERTY | "KeyboardInterrupt is recorded and reraised" |
| test_c19_oracle_huge_output_capped | PROPERTY | "huge outputs are capped" |
| test_c19_oracle_deep_nesting_unserializable | PROPERTY | "deep nesting is named unserializable" |
| test_c19_oracle_unserializable_value_named | PROPERTY | as above |
| test_c19_oracle_under_cap_proceeds | PROPERTY | "under-cap outputs proceed" |
| test_c19_oracle_wrong_types_still_fail | PROPERTY | "wrong types still fail" |
| test_c19_backend_evil_bool_fails_closed | PROPERTY | "evil backend bools fail closed" |
| test_c19_shadow_append_enospc_named | PROPERTY | "ENOSPC is named" |
| test_c19_shadow_append_recovers_after_enospc | PROPERTY | "appends recover after ENOSPC" |
| test_c19_plan_append_enospc_named | PROPERTY | "ENOSPC is named on the plan path" |
| test_c19_plan_10k_bounded | MIXED | "10k allocations are bounded" = PROPERTY; dt<300 perf pin = CHANGE-DETECTION |
| test_c19_plan_default_cap_holds | PROPERTY | "the default cap holds" (MAX_PLAN_UNITS is the stated cap) |
| test_c19_zero_goals_parse_error | PROPERTY | "zero goals is a parse error" |
| test_c19_zero_goals_driver_cli | PROPERTY | "zero goals is a plain CLI error" |
#### redteam_cycle1_test.py (27: 27 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_rt1_001_inf_measured_rejected | PROPERTY | "non-finite measured values are rejected" |
| test_rt1_001_nan_measured_rejected | PROPERTY | as above |
| test_rt1_001_neginf_measured_rejected | PROPERTY | as above |
| test_rt1_001_finite_float_still_ok | PROPERTY | "ordinary floats still serialize" |
| test_rt1_002_corrupt_receipt_is_verification_error | PROPERTY | "corrupt receipts are verification errors" |
| test_rt1_002_shadow_error_is_value_error | PROPERTY | "ShadowError is a ValueError" |
| test_rt1_002_missing_file_still_ok | PROPERTY | "a missing file verifies vacuously" |
| test_t_unicode_digits_deterministic | PROPERTY | "unicode digits are rejected deterministically" |
| test_t_bom_is_missing_objective | PROPERTY | "a BOM is not an objective" |
| test_t_note_body_line_is_trailer_error | PROPERTY | "body lines that look like trailers are errors" |
| test_t_dup_depends_preserved | PROPERTY | "duplicate depends are preserved" |
| test_t_out_of_order_goals_sorted | PROPERTY | "out-of-order goals are sorted" |
| test_t_crlf_parses | PROPERTY | "CRLF parses" |
| test_t_10mb_line_no_redos | PROPERTY | "a 10MB line: no ReDoS, bounded error" |
| test_t_bad_units_hard_constraint | PROPERTY | "bad units -> HARD_CONSTRAINT" |
| test_t_units_i64max_over_refused | PROPERTY | "i64max+1 -> HARD_CONSTRAINT" |
| test_t_units_i64max_valid_but_over_budget | PROPERTY | "valid-but-over-budget -> BUDGET_EXCEEDED" |
| test_t_200_deep_chain_terminates | PROPERTY | "a 200-deep chain terminates" |
| test_t_retry_bogus_class_raises | PROPERTY | "bogus classes raise" |
| test_t_retry_bad_tier_raises | PROPERTY | "bad tiers raise" |
| test_t_retry_attempt_zero_raises | PROPERTY | "attempt zero raises" |
| test_t_retry_huge_attempt_bounded | PROPERTY | "huge attempts resolve to the exhausted action" |
| test_t_t3_envelope_none_prompt_rejected | PROPERTY | "a None prompt ref is rejected" |
| test_t_prompt_duplicate_rejected | PROPERTY | "duplicate prompts are rejected" |
| test_t_subdivide_giant_paragraph_terminates | PROPERTY | "giant paragraphs subdivide and terminate" |
| test_t_group_3000_goals_terminates | PROPERTY | "3000 goals group and terminate" |
| test_t_standalone_unknown_ctx_ref_false | PROPERTY | "unknown context refs are not standalone" |

#### redteam_cycle20_test.py (22: 22 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_j007_envelope_id_differs_per_run | PROPERTY | "envelope IDs are run-scoped" |
| test_j007_legacy_id_stable | PROPERTY | "legacy IDs are stable" |
| test_j007_cross_run_replay_fails | PROPERTY | "cross-run replays fail" |
| test_j001_plan_refuses_killed | PROPERTY | "a killed plan is refused" |
| test_j001_kill_preset_aborts_run | PROPERTY | "a preset kill aborts with zero dispatches" |
| test_j001_kill_mid_run_halts_dispatch | PROPERTY | "a mid-run kill halts further dispatch" |
| test_j011_second_live_run_to_sealed_dir_refused | PROPERTY | "a second live run to a sealed dir is refused" |
| test_j008_garbage_fails | PROPERTY | "garbage fails" |
| test_j008_short_garbage_fails_min_chars | PROPERTY | "short garbage fails min_chars" |
| test_j008_goal_engaging_text_passes | PROPERTY | "engaging text passes" |
| test_j008_rogue_worker_run_dead_letters | PROPERTY | "a rogue worker run dead-letters" |
| test_j002_no_sleep_when_backoff_zero | PROPERTY | "no sleep when backoff is zero" |
| test_j004_goal_bomb_rejected | PROPERTY | "a goal bomb is rejected at MAX_GOALS" |
| test_j004_at_cap_accepted | PROPERTY | "at-cap is accepted" |
| test_j009_keyed_seal_verifies_with_key | PROPERTY | "a keyed seal verifies with the key" |
| test_j009_keyed_seal_without_key_fails_closed | PROPERTY | "a keyed seal without the key fails closed" |
| test_j009_reseal_without_key_detected | PROPERTY | "a reseal without the key is detected" |
| test_j009_unkeyed_seal_declared | PROPERTY | "an unkeyed seal is declared, never hidden" |
| test_j010_in_window_monotone_passes | PROPERTY | "in-window monotone timestamps pass" |
| test_j010_backdated_fails | PROPERTY | "backdated timestamps fail" |
| test_j010_non_monotone_fails | PROPERTY | "non-monotone timestamps fail" |
| test_j010_unparseable_fails | PROPERTY | "unparseable timestamps fail" |

#### redteam_cycle21_test.py (16: 14 PROPERTY / 2 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_j012_smuggled_directive_refused | PROPERTY | "smuggled directives are refused" |
| test_j012_refusal_names_pattern | PROPERTY | "the refusal names the J-012 pattern" |
| test_j012_legit_wo_passes | PROPERTY | "legitimate work orders pass" |
| test_j012_canary_request_keeps_intent | PROPERTY | "a canary request keeps its intent fields" |
| test_t1_envelope_carries_t3_texts | PROPERTY | "the T1 envelope carries T3 texts" |
| test_t1_prompt_renders_grounding | PROPERTY | "T3 grounding renders in the T1 prompt" |
| test_composition_catches_drift | PROPERTY | "composition catches drift" (missing==["fetch_read"] is fixture evidence, not a mechanism label) |
| test_composition_third_party_unknown | PROPERTY | "third-party deps are unknown" |
| test_composition_agreeing_passes | PROPERTY | "agreeing compositions pass" |
| test_composition_non_python_skipped | PROPERTY | "non-Python compositions are skipped" |
| test_driver_seals_composition_verdict | PROPERTY | "the driver seals the composition verdict" |
| test_materialize_dir_parses | CHANGE-DETECTION | pins the materialize_dir parse |
| test_materialize_dir_rejects_escape | PROPERTY | "escapes are rejected" |
| test_materialize_copies_artifacts | PROPERTY | "artifacts are copied" |
| test_materialize_cli_flag_overrides | CHANGE-DETECTION | pins the CLI override behavior |
| test_materialize_refuses_symlink_escape | PROPERTY | "symlink escapes are refused" |

#### redteam_cycle2_test.py (18: 18 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_rt2_001_garbage_state_rejected | PROPERTY | "garbage states are rejected" |
| test_rt2_001_valid_states_accepted | PROPERTY | "valid states are accepted" |
| test_t_adapter_good_nested_dirs | PROPERTY | "nested dirs work" |
| test_t_adapter_malformed_fails_closed | PROPERTY | "malformed adapters fail closed" |
| test_t_adapter_raise_becomes_failed | PROPERTY | "adapter raises become failed attempts" |
| test_t_circular_bundle_deps_both_blocked_no_hang | PROPERTY | "circular bundle deps are blocked, never hung on" |
| test_t_self_dep_bundle_terminal_ref_schedulable | PROPERTY | "self-dep terminal refs stay schedulable" |
| test_t_unknown_pool_refused_unavailable | PROPERTY | "unknown pools are refused as unavailable" |
| test_t_reconcile_unknown_id_silent_noop | PROPERTY | "reconciling an unknown id is a silent noop" |
| test_t_idempotency_key_no_double_spend | PROPERTY | "no double spend" |
| test_t_sweep_expired_frees_capacity | PROPERTY | "sweeps free capacity" |
| test_t_non_rpm_kind_refused | PROPERTY | "non-RPM kinds are refused" |
| test_t_t3_check_wrong_tier_raises | PROPERTY | "wrong-tier checks raise" |
| test_t_t2_check_empty_artifacts_fails | PROPERTY | "empty artifacts fail" |
| test_t_unknown_goal_type_partitions_normally | PROPERTY | "unknown goal types partition normally" |
| test_t_shadow_plan_govern_crash_recorded | PROPERTY | "a governor crash is recorded" |
| test_t_shadow_latest_plan_missing_none | PROPERTY | "a missing plan file -> None" |
| test_t_shadow_verify_chain_bad_signature | PROPERTY | "bad signatures fail the chain" |

#### redteam_cycle3_test.py (19: 17 PROPERTY / 2 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_rt3_001_fuzz_chain_never_raises | PROPERTY | "30 seeded trials never raise" |
| test_rt3_002_dependent_goals_not_t3 | PROPERTY | "dependent goals route to tier-2 bundles" |
| test_rt3_003_reserve_race_single_winner | PROPERTY | "a reserve race has exactly one winner" |
| test_rt3_004_idempotency_race_single_reservation | PROPERTY | "an idempotency race makes exactly one reservation" |
| test_rt3_005_replay_restores_accounting | PROPERTY | "replay restores accounting" |
| test_rt3_006_idempotency_survives_crash | PROPERTY | "idempotency survives a crash" |
| test_t_same_work_order_same_id | PROPERTY | "work order IDs are content-derived" |
| test_t_double_release_no_double_free | PROPERTY | "double release never double-frees" |
| test_t_sweep_empty_noop | PROPERTY | "sweeping an empty pool is a noop" |
| test_t_guard_bad_action_raises | PROPERTY | "bad guard actions raise" |
| test_t_retryloop_exhaustion_dead_letters | PROPERTY | "exhaustion -> dead_letter / failed" |
| test_t_prompt_version_ordering | CHANGE-DETECTION | pins the version ordering |
| test_t_prompt_tamper_rejected | PROPERTY | "prompt tampering is rejected" |
| test_t_prompt_unknown_pin_keyerror | PROPERTY | "unknown pins raise KeyError" |
| test_t_prompt_wrong_sha_rejected | PROPERTY | "wrong SHAs are rejected" |
| test_t_prompt_pin_returns_latest | CHANGE-DETECTION | pins latest-version resolution |
| test_t_self_depends_on_rejected | PROPERTY | "self-depends are rejected" |
| test_t_empty_group_rejected | PROPERTY | "empty groups are rejected" |
| test_t_envelope_tamper_breaks_chain | PROPERTY | "envelope tampering breaks the chain" |

#### redteam_cycle4a_test.py (26: 26 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_rt4a_spec_shape_rejected | PROPERTY | "malformed specs are plain errors" |
| test_rt4a_empty_spec_is_none | PROPERTY | "empty specs -> None" |
| test_rt4a_import_side_effect_runs | PROPERTY | "import side effects are documented" |
| test_rt4a_import_raise_is_plain | PROPERTY | "import raises are plain errors" |
| test_rt4a_init_args_rejected | PROPERTY | "init-args classes are rejected plainly" |
| test_rt4a_noexec_rejected | PROPERTY | "non-callable execute is rejected" |
| test_rt4a_loader_systemexit_fixed | PROPERTY | "C4A-001 fixed: SystemExit at instantiation is a plain error" |
| test_rt4a_loader_exitinit_fixed | PROPERTY | "C4A-001 fixed, hostile-module variant" |
| test_rt4a_cli_bad_spec_plain_error | PROPERTY | "bad specs are plain CLI errors" |
| test_rt4a_cli_live_no_adapter | PROPERTY | "--live without --adapter is a plain error" |
| test_rt4a_cli_live_e2e_ok | PROPERTY | "a valid spec loads and seals receipts" |
| test_rt4a_execute_systemexit_failed | PROPERTY | "C4A-002 fixed: SystemExit from execute() is a named failed attempt" |
| test_rt4a_execute_systemexit_nocode | PROPERTY | "bare SystemExit() is a named failed attempt" |
| test_rt4a_execute_kbd_closes_then_raises | PROPERTY | "KeyboardInterrupt still aborts the run" |
| test_rt4a_execute_malformed_failed | PROPERTY | "malformed execute() returns are named failed attempts" |
| test_rt4a_seam_missing_status | PROPERTY | "missing status is an AdapterError" |
| test_rt4a_seam_empty_text | PROPERTY | "empty artifact text is an AdapterError" |
| test_rt4a_seam_success_ok | PROPERTY | "well-formed executions succeed" |
| test_rt4a_seam_huge_passthrough | PROPERTY | "no output-side cap (design note R6)" |
| test_rt4a_seam_midcall_raise_fixed | PROPERTY | "C4A-003 fixed: mid-call raises are logged" |
| test_rt4a_seam_none_payload_fixed | PROPERTY | "C4A-004 fixed: non-dict payloads are logged" |
| test_rt4a_seam_systemexit_propagates | PROPERTY | "SystemExit from the provider propagates" |
| test_rt4a_usage_log_no_secrets | PROPERTY | "usage-log lines never carry secret material" |
| test_rt4a_reload_no_reexec | PROPERTY | "reloading never re-executes the module" |
| test_rt4a_cached_checks_hold | PROPERTY | "validation runs against the cached module" |
| test_rt4a_prepoison_checks_hold | PROPERTY | "a pre-poisoned sys.modules entry never bypasses validation" |

#### redteam_cycle4b_test.py (21: 21 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_kill_before_log_no_leak | PROPERTY | "kill before the log -> no leak" |
| test_kill_after_log_no_loss | PROPERTY | "kill after the log -> no loss" |
| test_kill_mid_fsync_consistent | PROPERTY | "kill mid-fsync -> consistent state" |
| test_torn_tail_dropped | PROPERTY | "a torn tail is dropped and noted" |
| test_torn_released_failclosed | PROPERTY | "torn released entries fail closed" |
| test_full_line_no_newline_applied | PROPERTY | "a full line without a newline is applied" |
| test_inflight_reheld_after_restart | PROPERTY | "in-flight reservations are re-held after restart" |
| test_replay_expires_dead_holds | PROPERTY | "replay expires dead holds" |
| test_sweep_ttl_minus1_holds | PROPERTY | "TTL boundary: minus-1 holds" |
| test_sweep_ttl_exact_boundary | PROPERTY | "TTL boundary: exact expires" |
| test_sweep_ttl_plus1_expires | PROPERTY | "TTL boundary: plus-1 expires" |
| test_double_replay_noop | PROPERTY | "double replay is a noop" |
| test_log_deleted_flagged_fresh | PROPERTY | "a deleted log -> flagged fresh" |
| test_log_swapped_unknown_pool | PROPERTY | "a swapped log keeps unknown pools safe" |
| test_log_is_dir_raises | PROPERTY | "a directory log raises" |
| test_corrupt_middle_line_skipped | PROPERTY | "a corrupt middle line is skipped" |
| test_malformed_reserved_skipped | PROPERTY | "malformed reserved lines are skipped" |
| test_bad_consumed_keeps_hold | PROPERTY | "a bad consumed line keeps the hold" |
| test_unknown_event_noted | PROPERTY | "unknown events are noted, never crash" |
| test_routine_events_silent | PROPERTY | "routine events are silent" |
| test_clean_log_no_anomalies | PROPERTY | "a clean log has no anomalies" |

#### redteam_cycle4c_test.py (21: 21 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_16w_no_torn_lines_big | PROPERTY | "concurrent appends never tear lines" |
| test_16w_sealed_receipts_intact | PROPERTY | "sealed receipts stay intact under concurrency" |
| test_fork_detected_chain_break | PROPERTY | "a fork is detected as a chain break" |
| test_8w_compare_no_fork | PROPERTY | "concurrent comparators keep one linear chain" |
| test_4w_plans_no_fork | PROPERTY | "concurrent plan builders keep a linear chain" |
| test_torn_tail_verify_fails_closed | PROPERTY | "a torn tail fails verify closed" |
| test_torn_mid_actuals_skip1 | PROPERTY | "a torn mid line is skipped and counted" |
| test_torn_tail_latest_plan_prev | PROPERTY | "the tail seal survives a torn tail" |
| test_torn_tail_seal_prev | PROPERTY | as above |
| test_nondict_lines_skipped | PROPERTY | "wrong-shaped lines are skipped, never crash" |
| test_deep_nesting_no_crash | PROPERTY | "100k-deep JSON never escapes RecursionError" |
| test_bad_utf8_no_crash | PROPERTY | "invalid UTF-8 never escapes UnicodeDecodeError" |
| test_empty_variants_vacuous | PROPERTY | "empty chains verify vacuously" |
| test_missing_files_defaults | PROPERTY | "missing files -> defaults" |
| test_verify_races_appends | PROPERTY | "verify racing appends never reports spuriously" |
| test_wrong_schema_rejected | PROPERTY | "wrong schemas are rejected" |
| test_unknown_field_rejected | PROPERTY | "unknown fields are rejected" |
| test_bad_class_rejected | PROPERTY | "bad classes are rejected" |
| test_plan_in_receipts_rejected | PROPERTY | "plans are never valid receipts" |
| test_i64_overflow_mint_rejected | PROPERTY | "the i64 contract holds at mint time" |
| test_good_receipts_verify | PROPERTY | "genuine comparator output verifies" |

#### redteam_cycle5a_test.py (18: 18 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_rt5a_traversal_rejected | PROPERTY | "traversal is refused" |
| test_rt5a_dotdot_spelled_exactly | PROPERTY | "an in-cwd .. is honored verbatim" |
| test_rt5a_abs_outside_rejected | PROPERTY | "absolute run-dirs outside the cwd are refused" |
| test_rt5a_abs_uncreatable_plain_err | PROPERTY | "uncreatable run-dirs are plain errors" |
| test_rt5a_abs_inside_ok | PROPERTY | "absolute run-dirs inside the cwd work" |
| test_rt5a_chain_symlink_rejected | PROPERTY | "symlink chains are rejected" |
| test_rt5a_arg_symlink_rejected | PROPERTY | "a symlinked --run-dir is rejected" |
| test_rt5a_planted_link_refused | PROPERTY | "a planted link is refused; the victim stays intact" |
| test_rt5a_nested_link_component_refused | PROPERTY | "nested symlink components are refused" |
| test_rt5a_foreign_receipt_refused | PROPERTY | "foreign receipts are refused" |
| test_rt5a_garbage_receipt_refused | PROPERTY | "garbage receipts are treated as foreign" |
| test_rt5a_rerun_same_wo_ok | PROPERTY | "re-running the same WO is ok; a different WO to a sealed dir is refused" |
| test_rt5a_rundir_is_file | PROPERTY | "a run-dir colliding with a file is a plain error" |
| test_rt5a_readonly_plain_error | PROPERTY | "a read-only run dir is a plain error" |
| test_rt5a_shadow_symlink_rejected | PROPERTY | "symlinked run dirs are rejected on the shadow path" |
| test_t5a_open_rundir_nested_create | PROPERTY | "nested dirs are created" |
| test_t5a_open_rundir_none_uses_default | PROPERTY | "None falls back to runs/<run_id>" |
| test_t5a_open_rundir_rejects_link | PROPERTY | "symlink chains raise RunDirError" |

#### redteam_cycle5b_test.py (27: 26 PROPERTY / 1 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_genuine_receipt_passes | PROPERTY | "a genuine receipt passes" |
| test_forged_receipt_wrong_task_fails | PROPERTY | "a forged receipt fails with a named reason" |
| test_forged_receipt_tampered_fails | PROPERTY | "a tampered receipt fails" |
| test_receipt_unsealed_fails | PROPERTY | "an unsealed receipt fails" |
| test_ref_skipped_when_not_passing | PROPERTY | "the ref is skipped when not passing" |
| test_receipt_replay_same_task_passes | PROPERTY | "replaying the same task passes" |
| test_stale_policy_receipt_fails | PROPERTY | "a stale-policy receipt fails" |
| test_policy_version_pin | CHANGE-DETECTION | pins the gov-1.1 policy version |
| test_oracle_none_fails | PROPERTY | "a None oracle result fails" (oracle fail-closed decision table) |
| test_oracle_nondict_fails | PROPERTY | as above |
| test_oracle_truthy_verdict_fails | PROPERTY | as above |
| test_oracle_unknown_keys_fail | PROPERTY | as above |
| test_oracle_bad_refs_fail | PROPERTY | as above |
| test_oracle_bad_measured_fail | PROPERTY | as above |
| test_oracle_bad_measured_values_fail | PROPERTY | as above |
| test_oracle_pass_without_evidence_fails | PROPERTY | "pass-without-evidence fails" |
| test_oracle_empty_dict_unknown | PROPERTY | "an empty dict is unknown" |
| test_oracle_systemexit_converts | PROPERTY | "SystemExit converts to a named failure" |
| test_oracle_keyboardinterrupt_reraises | PROPERTY | "KeyboardInterrupt is recorded and reraised" |
| test_receipt_ref_is_directory_fails | PROPERTY | "a directory ref fails" |
| test_receipt_ref_unreadable_fails | PROPERTY | "an unreadable ref fails" |
| test_receipt_ref_huge_sparse_fails | PROPERTY | "a huge sparse ref fails" |
| test_receipt_ref_device_fails | PROPERTY | "a device ref fails" |
| test_receipt_ref_missing_fails | PROPERTY | "a missing ref fails" |
| test_receipt_ref_nonstring_fails | PROPERTY | "a non-string ref fails" |
| test_receipt_corrupt_json_fails | PROPERTY | "corrupt JSON fails" |
| test_receipt_wrong_schema_fails | PROPERTY | "a wrong schema fails" |

#### redteam_cycle5c_test.py (19: 19 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_c5c_within_spread_eq_bound | PROPERTY | "at the bound passes" |
| test_c5c_within_spread_over_bound | PROPERTY | "over the bound fails" |
| test_c5c_within_float_bound_rejected | PROPERTY | "float bounds are rejected" |
| test_c5c_dangling_item_id_fails | PROPERTY | "dangling item ids are named" |
| test_c5c_dangling_no_artifacts_fails | PROPERTY | as above |
| test_c5c_zero_member_bundle_fails | PROPERTY | "zero-member bundles fail" |
| test_c5c_zero_member_empty_fails | PROPERTY | as above |
| test_c5c_dup_item_ids_deduped | PROPERTY | "duplicate item ids are deduped" |
| test_c5c_10000_refs_bounded | PROPERTY | "10k refs are bounded and deterministic" |
| test_c5c_nonserial_content_rejected | PROPERTY | "non-serializable content is rejected" |
| test_c5c_measured_nondict_rejected | PROPERTY | "non-dict measured is rejected" |
| test_c5c_agree_bad_value_rejected | PROPERTY | "bad agree values are rejected" |
| test_c5c_within_empty_arts_no_crash | PROPERTY | "empty artifacts never crash" |
| test_c5c_undeclared_artifact_counts | PROPERTY | "undeclared artifacts are counted" |
| test_c5c_5000_goal_group_bounded | PROPERTY | "a 5000-goal group is bounded" |
| test_c5c_group_id_wo_namespaced | PROPERTY | "group ids are work-order-namespaced" |
| test_c5c_dangling_dep_raises | PROPERTY | "dangling deps raise" |
| test_c5c_stale_t3_units_raises | PROPERTY | "stale T3 units raise" |
| test_c5c_str_dep_rejected | PROPERTY | "string deps are rejected" |

#### redteam_cycle6b_test.py (16: 16 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_fuzz_never_raises_names_construct | PROPERTY | "fuzzing never raises" |
| test_fuzz_valid_pipeline_property | PROPERTY | "valid fuzz flows end-to-end" |
| test_c6b001_spaced_colon_trailer | PROPERTY | "spaced-colon trailers are accepted" |
| test_c6b001_spaced_colon_empty_value | PROPERTY | "empty values are rejected" |
| test_c6b002_lone_surrogate_plain_error | PROPERTY | "lone surrogates are plain errors" |
| test_c6b003_regex_language_equivalent | PROPERTY | "the regexes are language-equivalent" |
| test_c6b003_regex_linear_time | PROPERTY | "matching is linear-time, never ReDoS" |
| test_c6b004_long_line_bounded_error | PROPERTY | "long lines produce bounded errors" |
| test_c6b004_long_trailer_key_bounded | PROPERTY | "long trailer keys are bounded" |
| test_c6b004_long_manifest_key_bounded | PROPERTY | "long manifest keys are bounded" |
| test_c6b004_validate_echo_bounded | PROPERTY | "validation echoes are bounded" |
| test_adversarial_numbering | PROPERTY | "adversarial numbering is handled" |
| test_manifest_conflict_plain_error | PROPERTY | "manifest conflicts are plain errors" |
| test_manifest_agreement_and_fill_ok | PROPERTY | "manifest agreement fills correctly" |
| test_manifest_conflict_fuzz | PROPERTY | "fuzz conflicts are named" |
| test_determinism_byte_identical | PROPERTY | "parsing is byte-identical deterministic" |

#### redteam_cycle6c_test.py (27: 27 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_c6c_traversal_strings_inert | PROPERTY | "traversal strings are inert" |
| test_c6c_ten_mb_rejected | PROPERTY | "10MB artifacts are rejected" |
| test_c6c_exactly_at_cap_accepted | PROPERTY | "at-cap artifacts are accepted" |
| test_c6c_cap_plus_one_rejected | PROPERTY | "cap+1 artifacts are rejected" |
| test_c6c_null_bytes_roundtrip | PROPERTY | "null bytes round-trip" |
| test_c6c_receipt_shaped_json_not_receipt | PROPERTY | "receipt-shaped JSON is not a receipt" |
| test_c6c_nonstring_artifact_malformed | PROPERTY | "non-string artifacts are malformed" |
| test_c6c_lone_surrogate_sealed | PROPERTY | "lone surrogates seal, never crash" |
| test_c6c_dotdot_contained | PROPERTY | "dotdot is contained" |
| test_c6c_symlink_dir_contained | PROPERTY | "symlink dirs are contained" |
| test_c6c_write_oserror_sealed | PROPERTY | "write OSErrors seal" |
| test_c6c_planted_symlink_refused | PROPERTY | "planted symlinks are refused; the outside stays intact" |
| test_c6c_default_artifact_dir | PROPERTY | "the default artifact dir is used" |
| test_c6c_readonly_dir_plain_error | PROPERTY | "read-only dirs are plain errors" |
| test_c6c_always_retryable_terminates | PROPERTY | "always-retryable terminates at the cap" |
| test_c6c_alternating_fault_deterministic | PROPERTY | "alternating faults are deterministic" |
| test_c6c_no_retry_past_max_all_classes | PROPERTY | "no retry past max in any class" |
| test_c6c_tier1_always_blocked | PROPERTY | "T1 is always blocked" |
| test_c6c_max_attempts_one_boundary | PROPERTY | "max-attempts=1 boundary" |
| test_c6c_max_attempts_zero_boundary | PROPERTY | "max-attempts=0 boundary" |
| test_c6c_backoff_terminal_edges | PROPERTY | "terminal edges have zero backoff" |
| test_c6c_retry_storm_bounded | PROPERTY | "retry storms are bounded" |
| test_c6c_storm_dead_letters_bounded | PROPERTY | "storm dead-letters are bounded" |
| test_c6c_closed_vocabulary_accepted | PROPERTY | "the closed vocabulary is accepted" |
| test_c6c_fuzz_rejected | PROPERTY | "fuzz inputs are rejected" |
| test_c6c_nonstr_rejected | PROPERTY | "non-strings are rejected" |
| test_c6c_str_subclass_consistent | PROPERTY | "str subclasses are consistent" |

#### redteam_cycle7a_test.py (9: 9 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_6a_mp_no_fork | PROPERTY | "concurrent appends never fork" |
| test_6a_mp_kill_midway | PROPERTY | "kill midway: the complete prefix verifies" |
| test_6a_byzantine_fork | PROPERTY | "a fork fails closed" |
| test_6a_byzantine_replay | PROPERTY | "a replay fails closed" |
| test_6a_byzantine_splice | PROPERTY | "a splice fails closed" |
| test_6a_byzantine_tamper | PROPERTY | "tampering fails closed" |
| test_6a_byzantine_garbage_prev | PROPERTY | "a garbage prev_hash breaks the chain" |
| test_6a_sigkill_releases_flock | PROPERTY | "the kernel releases the advisory lock on SIGKILL" |
| test_6a_torn_tail_failclosed | PROPERTY | "a torn tail fails closed naming the line" |

#### redteam_cycle7b_test.py (4: 3 PROPERTY / 1 CHANGE-DETECTION / 0 MIXED)

| test | class | note |
|---|---|---|
| test_7b_runid_unique_inproc | PROPERTY | "run IDs are unique in-process" |
| test_7b_runid_unique_multiproc | PROPERTY | "run IDs are unique across processes" |
| test_7b_concurrent_runs_no_clobber | PROPERTY | "concurrent runs never clobber" |
| test_7b_run_id_shape_kept | CHANGE-DETECTION | pins the `run-` prefix / suffix shape |

#### redteam_cycle7c_test.py (6: 6 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_7c_verify_under_concurrent_append | PROPERTY | "verify never reports spuriously under concurrency" |
| test_7c_truncation_silent | PROPERTY | "truncation: the prefix still verifies (documented)" |
| test_7c_midfile_corrupt_bricks_verify | PROPERTY | "a corrupt mid-file line bricks verify" |
| test_7c_caller_chain_fields_ignored | PROPERTY | "byzantine chain fields are ignored" |
| test_7c_legacy_prefix_tamper_detected | PROPERTY | "legacy-prefix tampering breaks the genesis seal" |
| test_7c_full_rewrite_verifies | PROPERTY | "a full recomputed rewrite verifies (documented boundary)" |

#### redteam_cycle8d_test.py (5: 5 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_8d_cost_bomb_refused | PROPERTY | "a 5MB prompt is refused; the provider is never touched" |
| test_8d_prompt_cap_boundary | PROPERTY | "the cap boundary holds" |
| test_8d_hostile_envelope_shapes | PROPERTY | "hostile envelope shapes fail closed" |
| test_8d_pace_nan_clock | PROPERTY | "a NaN clock fails closed" |
| test_8d_empty_success_still_refused | PROPERTY | "empty success stays refused (behavior lock)" |

#### redteam_cycle8e_test.py (10: 9 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_8e_mismatch_fails_closed | PROPERTY | "pool mismatches fail closed" |
| test_8e_alias_normalized | PROPERTY | "provider aliases normalize" |
| test_8e_unknown_provider_fails_closed | PROPERTY | "unknown providers fail closed" |
| test_8e_deepseek_pool_seeded | MIXED | "the pool is seeded with policy provenance" = PROPERTY; `limit == 6` = CHANGE-DETECTION |
| test_8e_override_plan_reserves_deepseek | PROPERTY | "override plans reserve deepseek" |
| test_8e_crash_replay_inflight | PROPERTY | "crash replay restores in-flight reservations" |
| test_8e_crash_torn_tail | PROPERTY | "a torn tail is noted on replay" |
| test_8e_crash_byzantine_lines | PROPERTY | "byzantine lines are noted on replay" |
| test_8e_double_replay_no_double_hold | PROPERTY | "double replay never double-holds" |
| test_8e_expired_not_resurrected | PROPERTY | "expired reservations are never resurrected" |

#### redteam_cycle9_test.py (17: 16 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_9a_seal_nondict | PROPERTY | "a nondict seal is a named violation" |
| test_9a_seal_missing_fails_closed | PROPERTY | "a missing seal fails closed" |
| test_9a_old_schema_fails_closed | PROPERTY | "an old schema fails closed" |
| test_9a_extra_fields_ignored | PROPERTY | "extra fields are ignored" |
| test_9a_attempt_entries_hostile | PROPERTY | "hostile attempt entries are named" |
| test_9a_digest_wrong_type | PROPERTY | "a wrong-type digest is named" |
| test_9a_receipt_not_dict | PROPERTY | "a non-dict receipt is malformed" |
| test_9b_fuzz_invariants | PROPERTY | "fuzzing preserves the invariants" |
| test_9b_boundary_counts | PROPERTY | "boundary counts hold" |
| test_9b_subdivided_singleton_ids_unique | PROPERTY | "9B-2 regression: subdivided singleton IDs are unique" |
| test_9b_malformed_pw_fails_closed | PROPERTY | "malformed work orders fail closed" |
| test_9c_duplicate_actual_ids | PROPERTY | "duplicate actual IDs dedupe by task_id" |
| test_9c_order_diff_deterministic | PROPERTY | "ORDER_DIFF is deterministic" |
| test_9c_provider_spoof_matrix | PROPERTY | "the spoof matrix classifies correctly" |
| test_9c_stream_slot_collision | PROPERTY | "a stream-slot collision: first wins" |
| test_9c_unplanned_and_unexecuted | PROPERTY | "unplanned and unexecuted classify correctly" |
| test_9c_500_scale | MIXED | "500 allocations complete sealed" = PROPERTY; dt<60 perf pin = CHANGE-DETECTION |

#### redteam_wave5_test.py (29: 28 PROPERTY / 0 CD / 1 MIXED)

| test | class | note |
|---|---|---|
| test_rt5_giant_goal_number_plain_error | PROPERTY | "giant goal numbers are plain errors" |
| test_rt5_giant_depends_on_plain_error | PROPERTY | "giant depends-on are plain errors" |
| test_rt5_giant_context_ref_fails_closed | PROPERTY | "giant context refs fail closed" |
| test_rt5_minter_spoof_refused | PROPERTY | "a minter spoof is refused as AUTHORITY_VIOLATION" |
| test_rt5_minter_legit_allowed | PROPERTY | "a legit minter is allowed" |
| test_rt5_adapter_raise_is_failed_attempt | PROPERTY | "adapter raises are failed attempts" |
| test_rt5_str_artifact_dir_writes | PROPERTY | "a string artifact dir writes" |
| test_rt5_verify_receipt_valid | PROPERTY | "a valid receipt verifies" |
| test_rt5_receipt_tampered_artifact | PROPERTY | "a tampered artifact is detected" |
| test_rt5_verify_receipt_transplanted | PROPERTY | "a transplanted receipt is detected" |
| test_rt5_verify_receipt_tampered_seal | PROPERTY | "a tampered seal is detected" |
| test_rt5_stop_from_unknown_state | PROPERTY | "stopping from an unknown state passes" |
| test_rt5_stop_to_nonterminal_refused | PROPERTY | "stopping to a non-terminal state is refused" |
| test_rt5_route_unknown_state_fails | PROPERTY | "routing an unknown state fails" |
| test_rt5_tristate_rejects_nonbool | PROPERTY | "non-bool tristates are rejected" |
| test_rt5_checkresult_tristate_still_ok | PROPERTY | "tristate check results still work" |
| test_rt5_bare_boolean_evidence_rejected | PROPERTY | "bare boolean evidence is rejected" |
| test_rt5_prompt_index_traversal_rejected | PROPERTY | "prompt-index traversal is rejected" |
| test_rt5_prompt_index_sibling_rejected | PROPERTY | "prompt-index siblings are rejected" |
| test_rt5_tier4_rejected_allocate | PROPERTY | "there is no fourth tier (allocate)" |
| test_rt5_tier4_rejected_worker | PROPERTY | "there is no fourth tier (worker)" |
| test_rt5_tier4_rejected_checks | PROPERTY | "there is no fourth tier (checks)" |
| test_rt5_tier4_rejected_retry | PROPERTY | "there is no fourth tier (retry)" |
| test_rt5_tier4_rejected_schedule | PROPERTY | "there is no fourth tier (schedule)" |
| test_rt5_bad_tier_values_rejected | PROPERTY | "bad tier values are rejected" |
| test_rt5_thread_race_no_double_spend | MIXED | "no double spend under a thread race" = PROPERTY; the exact 39-thread count = CHANGE-DETECTION |
| test_rt5_reservation_expiry_midflight | PROPERTY | "mid-flight expiry is handled" |
| test_rt5_replayed_ref_gate_holds | PROPERTY | "the replayed-ref gate holds" |
| test_rt5_duplicate_delivery_single_spend | PROPERTY | "duplicate delivery spends once" |

#### redteam_wo_battery_test.py (3: 3 PROPERTY / 0 / 0)

| test | class | note |
|---|---|---|
| test_battery_parse_rejects | PROPERTY | "malformed inputs -> named errors" |
| test_battery_validate_rejects | PROPERTY | "malformed records -> named errors" |
| test_battery_never_raises_on_hostile_types | PROPERTY | "hostile types never raise" |

### Lane-4B totals

**752 tests: 673 PROPERTY / 45 CHANGE-DETECTION / 34 MIXED.**
(283 non-redteam: 218/39/26; 469 redteam: 455/6/8. Red-team files are
455/469 PROPERTY — attack invariants dominate; the pins are perf
bounds, vocabulary pins, and shape pins.)

### Verification status (2026-10-10, lane 4B)

- ph_cycle54: 10/10 pass post-rewrite (4 assertions rewritten to
  name-membership + cardinality; docstrings declare PROPERTY).
- All other modified files: label-only changes (comment insertions, zero
  behavioral effect); `py_compile` clean on every touched file.
- Full per-file test runs were not re-run for label-only files (comments
  cannot change behavior); the rewritten file was run green.
- No test deleted. No guardrail weakened: the rewritten assertions keep
  cardinality where the hermetic single-tamper tests had it.
## Round 3 — R-7 per-test classification, lane 4A (2026-10-10)

**Split:** the 93 queued files sorted via `ls | sort`; lane 4A = queue files
1-46 (`allocate_test.py` ... `ph_cycle4_test.py`); lane 4B = files 47-93
(`ph_cycle50_test.py` ... `workorder_test.py`). Locale sort places `ph_cycle49_test.py`
at queue #45 (in scope, classified here) and `ph_cycle5_test.py` / `ph_cycle6_test.py`
after `ph_cycle50_test.py` (4B scope). 4B committed tags for those two files in 4bc13ec;
this lane's early pass had also tagged them before the boundary was verified — the
in-file labels were reconciled (3 divergences fixed to a single consistent label per
test; see notes below). `ph_cycle47_test.py` (queue #44) was unclaimed and is classified here.

**Method:** every test function carries an in-file docstring tag `PROPERTY:` /
`CHANGE-DETECTION:` / `MIXED:` (merged into existing docstrings; inserted where absent).
Tags are label-only: 0 behavior changes, `py_compile` clean on every file.

**Rewrites: none.** Grep over all 46 files found no assertions on exact drift-label
strings (`object-drift:`, `opaque-type-drift:`, etc.) or other implementation-coupled
expectations of the round-2 shape — the rewrite pattern did not occur in this half.
No guardrail weakened, nothing deleted.

### Per-file results (lane 4A)

| file | tests | PROPERTY | CHANGE-DETECTION | MIXED | test run |
|---|---|---|---|---|---|
| `allocate_test.py` | 27 | 18 | 2 | 7 | 27 passed |
| `checks_test.py` | 45 | 27 | 2 | 16 | 45 passed |
| `demo_e2e_test.py` | 1 | 0 | 1 | 0 | 1 passed |
| `dispatch_test.py` | 18 | 6 | 3 | 9 | 18 passed |
| `driver_laneA_test.py` | 17 | 3 | 14 | 0 | 9 passed, HANG at test 10 (pre-existing) |
| `driver_laneB_test.py` | 20 | 9 | 4 | 7 | 20 passed |
| `driver_laneC_test.py` | 35 | 25 | 3 | 7 | 35 passed |
| `driver_test.py` | 46 | 17 | 21 | 8 | 9 passed, HANG at test 10 (pre-existing) |
| `falsification_test.py` | 23 | 15 | 6 | 2 | 23 passed |
| `fold_separation_test.py` | 4 | 0 | 4 | 0 | 4 passed |
| `goaltypes_test.py` | 8 | 4 | 4 | 0 | 8 passed |
| `ledger_contract_test.py` | 7 | 4 | 0 | 3 | 9 passed |
| `live_adapters_test.py` | 24 | 14 | 4 | 6 | 24 passed |
| `partition_test.py` | 27 | 17 | 1 | 9 | 27 passed |
| `ph_cycle1_test.py` | 6 | 3 | 2 | 1 | 6 passed |
| `ph_cycle4_test.py` | 9 | 6 | 2 | 1 | 9 passed |
| `ph_cycle17_test.py` | 5 | 1 | 0 | 4 | 5 passed |
| `ph_cycle18_test.py` | 8 | 7 | 1 | 0 | 8 passed |
| `ph_cycle19_test.py` | 9 | 6 | 3 | 0 | 9 passed |
| `ph_cycle20_test.py` | 6 | 2 | 2 | 2 | 2 passed, HANG at test 3 (pre-existing) |
| `ph_cycle21_test.py` | 6 | 4 | 2 | 0 | 6 passed |
| `ph_cycle22_test.py` | 11 | 7 | 3 | 1 | 10 passed, 1 FAILED (pre-existing, live-ledger state) |
| `ph_cycle23_test.py` | 7 | 6 | 0 | 1 | 7 passed |
| `ph_cycle24_test.py` | 4 | 0 | 3 | 1 | 4 passed |
| `ph_cycle25_test.py` | 10 | 4 | 6 | 0 | 10 passed |
| `ph_cycle26_test.py` | 11 | 3 | 7 | 1 | 11 passed |
| `ph_cycle27_test.py` | 4 | 2 | 2 | 0 | 4 passed |
| `ph_cycle29_test.py` | 10 | 5 | 3 | 2 | 10 passed |
| `ph_cycle31_test.py` | 8 | 4 | 2 | 2 | 8 passed |
| `ph_cycle32_test.py` | 9 | 5 | 3 | 1 | 9 passed |
| `ph_cycle33_test.py` | 4 | 2 | 2 | 0 | 4 passed |
| `ph_cycle34_test.py` | 6 | 5 | 1 | 0 | 6 passed |
| `ph_cycle35_test.py` | 6 | 4 | 2 | 0 | 6 passed |
| `ph_cycle36_test.py` | 6 | 3 | 2 | 1 | 6 passed |
| `ph_cycle37_test.py` | 6 | 5 | 1 | 0 | 6 passed |
| `ph_cycle38_test.py` | 4 | 2 | 2 | 0 | 1 passed, HANG at test 2 (pre-existing) |
| `ph_cycle39_test.py` | 10 | 5 | 3 | 2 | 10 passed |
| `ph_cycle40_test.py` | 14 | 8 | 3 | 3 | 14 passed |
| `ph_cycle41_test.py` | 9 | 7 | 1 | 1 | 9 passed |
| `ph_cycle42_test.py` | 3 | 2 | 0 | 1 | 3 passed |
| `ph_cycle43_test.py` | 3 | 3 | 0 | 0 | 3 passed |
| `ph_cycle44_test.py` | 3 | 2 | 1 | 0 | 1 passed, HANG at test 2 (pre-existing) |
| `ph_cycle45_test.py` | 15 | 12 | 3 | 0 | 15 passed |
| `ph_cycle46_test.py` | 10 | 8 | 1 | 1 | 10 passed |
| `ph_cycle47_test.py` | 17 | 10 | 0 | 7 | 17 passed |
| `ph_cycle49_test.py` | 13 | 12 | 0 | 1 | 13 passed |

### Lane-4A totals

**554 tests: 314 PROPERTY / 132 CHANGE-DETECTION / 108 MIXED.**

### Verification status (2026-10-10, lane 4A)

- 40 files fully green (per-file `pytest -q`, `timeout 100-120`).
- 5 files hang on the **pristine tree** (verified via `git show HEAD:` copies run from
  /tmp — identical hang without this lane's changes; docstring tags cannot affect
  runtime). Root cause: repeated in-process driver runs (`driver.main`, `run_exec`,
  `run_dry_run`) blow up in `pipeline/code_snapshot.py` `_canon_function` / `_canon_value`
  mutual walk — cycle detection is per-path (`_seen` by id, frozenset union), not
  memoized, so the second/third run re-walks an exponentially larger structure left
  behind by the first run. Affects: `driver_laneA_test.py` (9 pass, hang at #10),
  `driver_test.py` (9 pass, hang at #10), `ph_cycle20_test.py` (2 pass, hang at #3),
  `ph_cycle38_test.py` (1 pass, hang at #2), `ph_cycle44_test.py` (1 pass, hang at
  #2). Filed as a product defect for routing — the audit machinery hangs its own
  driver; not fixed in this lane (out of scope).
- `ph_cycle22_test.py`: 10 pass, 1 pre-existing failure (`test_live_log_ledger_anchored`,
  a CHANGE-DETECTION test pinning live-ledger state; fails identically on the pristine
  file — the live ledger currently carries an unchained entry at line 249 after chained
  entries, written by other active lanes).
- No test deleted. No guardrail weakened.

### Cross-lane label reconciliation (ph_cycle5 / ph_cycle6, 4B-committed in 4bc13ec)

- `ph_cycle5_test.py::test_c14_code_ref_in_receipt`: this lane's docstring said MIXED,
  4B's comment said CHANGE-DETECTION. Resolved to **MIXED** (receipt sealing the code ref
  is the torn-read property; equality with the live ref is the pin). 4B's committed
  per-file table still lists it as CHANGE-DETECTION (5P/2CD/1M) — corrected in-file counts
  are 4P/2CD/2M. (Round-4 lane B correction 2026-10-10: `test_c14_witness_rewrite_boundary`
  DOES exist in the file at line 147 and is CHANGE-DETECTION in both file and table —
  the earlier claim that it doesn't exist was wrong. The real second ph_cycle5 divergence
  was `test_c14_witness_missing_is_not_a_violation`: in-file CHANGE-DETECTION, table said
  PROPERTY — fixed to CHANGE-DETECTION in commit 1c55252. No `test_c14_fresh_setup_compat`
  exists in the file.)
- `ph_cycle6_test.py::test_c15_composition_fail_gates_materialize`: docstring PROPERTY vs
  4B comment MIXED → resolved to **MIXED** (4B's reading is the sounder split).
- `ph_cycle6_test.py::test_c15_composition_pass_materializes`: docstring CHANGE-DETECTION
  vs 4B comment MIXED → resolved to **MIXED**. In-file labels now read 5P/0CD/4M; 4B's
  committed table says 7P/0CD/2M (lists `test_c15_verify_role_still_recorded_not_failed`
  and `test_c15_denylist_catches_wave6_paraphrases` as PROPERTY where in-file docstrings
  say MIXED) — 4B/parent to reconcile the table.

