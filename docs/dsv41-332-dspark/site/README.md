# Local tools: archival templates, not an installer

These are the site changes that went with the [engine backup](../README.md). `.in` files are
inert records of a specific two-host rollout. They contain placeholders, pinned hashes and
checks that will deliberately reject a different machine or deployment. They are **not** a
standalone service manager. Do not install the units, source a config, or run a switch from
this directory. The only self-contained runnable test here is `python3 -BI test_policy.py`.

## What's captured

* `compile.sh.in`, `candidate.conf.in`, `launch-strixfold.in`, `candidate_verify.py.in`:
  the build, serving profile, launcher and receipt verifier. The local verification step
  replaces the upstream verification report; never turn off both. The two environment flags
  are appended to the isolated serving environment by the launcher, not the shell profile.
  Apply the separate `patches/serve_lib.diff` at the repo root of a private deployment copy.
* `pack.py.in`, `independent.py.in`, `prefix.py.in`, `join.py.in`: archival incremental
  cache-building and independent verification code. Begin with the exact staged archive,
  not a generic EXL3 directory. `../planner/observed.json` keeps the layout pins only. Its
  three `tools` digests correspond to files in `tools/dsv41-hip/` at the repository root.
  A private planner root needs these three files in `source/` beside `observed.json`.
  The archive root needs `output/`, `strix-view/`, the original `long.diff`, recipe,
  normalization delta, rank provenance, and checksums. Build both tails, independently check
  every slice and verify all source and transfer digests **before** using the assembled
  caches. `join.py` replaces the footer only on a fresh copy, never on the original file.
  If the original prefix proof is unavailable, do a complete offline rebuild instead.
* `sensor.py.in`, `trim.py.in`, `trimtest.py.in`, `guard.py.in`, `policy.py`, `test_policy.py`:
  the final clean-page hint, per-host sampling, guard, decision rules and tests. `guard.py.in`
  corresponds to the **retained** version, which starts the sensor through `trim.py`.
  The coordinator monitors both ranks. Rollback can interrupt requests. A disconnected peer
  or failed storage can prevent recovery, so check the service independently after an alarm.
* `roll.py.in`, `switch.py.in`, both `.service.in` files, `smoke.py.in`, `exercise.py.in`,
  `compare.py.in`: coordinated transition, fail-safe and probes. These depend on the site's
  existing authenticated `llm_stack.py` and `llm_model.py` controllers, per-boot permits,
  SSH configuration, user systemd, sealed manifests and the original fallback build. None of
  those controllers or live receipts is installed by this branch. No guard is active just
  because these files are present. The rollout scripts can stop services and exchange entire
  directories. Keep them offline unless you own and have validated that complete environment.

## Restoring the templates privately

`@NODE0@`, `@NODE1@`, `@SSH_USER@`, `@CONTROL_ADDRESS@`, `@STRIPE_ADDRESS@`, `@LINK_PORT@`,
`@BIND_ADDRESS@`, `@BIND_PORT@`, `@LOOPBACK_ENDPOINT@` (host:port), `@SDK_ROOT@`, `@SDK_LIB@`,
`@RUN_ROOT@`, `@RUN_BASENAME@`, `@ARCHIVE_ROOT@` and `@PLANNER_ROOT@` replace local values.
Replace complete tokens only, retaining the literal `@` between SSH user and peer. Use only trusted,
validated values. The templates include sourced shell and remote commands. Keep addresses and
machine paths in private configuration, not the fork. Reconstruct into an empty, isolated tree;
strip `.in` there. Do not disable Python assertions, assume a clean host, or overwrite live files.

Verification placeholders `@OLD_CONFIG_SHA256@`, `@OLD_LAUNCH_SHA256@`, `@PROFILE_SHA256@`,
`@LAUNCH_SHA256@`, and `@SENSOR_SHA256@` stand for local file digests. Restore known-good
pins from trusted private records, not from an unchecked install. The public checksums cover
the masked files only. The original substitutions were reversed locally to verify the archive.
For another site, qualify all assets, update path and hash dependencies, create a new verified
deployment and plan, and enroll new per-host receipts. Rehearse rollback and verify the **old**
profile before cutover. The dormant bundle directory can hold the non-draft fallback after a
swap; identify contents by digest, not directory name. Preserve rollback controls and state
outside auto-pruned locations. No weights, binaries, site credentials, request logs, activation
markers, private addresses or machine-specific verification receipts are distributed here.

## Known issue in the historical transaction script

In the exception handler of `trial()` in `roll.py.in`, `cf` is undefined. If the old deployment
is still selected, that branch can raise `NameError` rather than checking whether the original
pair was left untouched. This does not affect the separate `recover` entry point or the inference
engine. The archival copy intentionally preserves it. Before reusing the rollout logic, replace
`sha(cf)` there with `sha(C/'strixfold.conf')` and exercise both a busy, unchanged pair and a
failure after a swap. Do not assume that a successful rollback after a swap tested both cases.
