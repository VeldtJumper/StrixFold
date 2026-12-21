# Restoring the 3.32 bpw TP2 snapshot

DeepSeek V4.1 Flash 1214 EXL3, two gfx1151 hosts, one stream. This is a **source backup**,
not an installer, a universal StrixFold configuration or a copy of the weights. The starting
commit is `bbc7e0b3fffbb2d6ce0f33409f2105aa4af7050c` (the earlier 1214 integration).
Use this branch for the exact deployed engine and build sources; site files are redacted.

## What changed

* [long.diff](patches/long.diff) bounds prefill work to 256 rows inside the 2,048-row protocol
  chunk. It reduces allocator blocks and expert-read staging and fetches BF16 token embeddings
  from the authenticated rank file as needed. Some allocator and loader changes apply even
  when paging is off.
* [dspark.diff](patches/dspark.diff) adds the same lookup to DSpark, including the noise rows.
  Only the embedding lookup sees local row numbers; the verifier and sampler still use global
  token IDs. No change to quantization or speculative acceptance rules was intended.
* Both deltas are **already in the source tree**. For review only, apply them in that order to
  a clean checkout of the base. The original build stripped the final newline of `model.zig`,
  `native.zig`, `prompt.zig`, `round.zig` and `weights.zig`. Those bytes are preserved on
  this branch, including the otherwise unchanged `native.zig`. The build targets are separate
  changes in `zig/build/hip_dsv41.zig`, not included in the two original diffs.
* [serve_lib.diff](patches/serve_lib.diff) is intentionally **not** applied to the generic
  launcher. Its site-specific admission check refuses anything except a 117 GiB estimated
  peak and 4 GiB reserve. Apply it only in a dedicated deployment copy with the matching
  site profile. The normal checkout retains the base launch policy.

## Check and build

Run from the repository root with the pinned Zig 0.17.0 and a matching ROCm SDK:

```sh
sha256sum --check --strict docs/dsv41-332-dspark/SHA256SUMS
python3 -BI docs/dsv41-332-dspark/site/test_policy.py
git apply --check docs/dsv41-332-dspark/patches/serve_lib.diff
unset TF_DS_PAGE_EMBED TF_DS_LONG_256 TF_DS_SMOKE_512
zig build -j2 ds-family-test --summary all -Dhip-include="$ROCM_PATH/include"
```

On the x86-64 build host, with the SDK environment configured:

```sh
zig build -j2 ds-host-bins test-dsv41-hip-host dsv41-hip-no-cuda \
    -Dhipcc="$ROCM_PATH/bin/hipcc" -Drocm="$ROCM_PATH" --summary all
```

The host target installs `tensorfold-native` and `tf-dsv41-lanes` under `zig-out/native-hip/bin`.
It does not install a complete kernel kit. The original build reused a verified gfx1151 kit.
Check its manifest, including the `dense.hip` source hash. Do not assume a stock kit is
interchangeable. If the kit is missing, use the [HIP build guide](../../tools/dsv41-hip/BUILD_AND_RUN.md)
for the build mechanics and requalify the result, not its stock model settings.

[snapshot.json](snapshot.json) records SHA-256 identities for the deployed sources, original
patches, kit, host binaries, required model assets and both verified rank files. The listed
`tools/dsv41-hip/serve_lib.sh` digest is **after** the optional site overlay. Newly built
binary hashes can vary; qualify and seal your own build instead of reusing old receipts.

## Inputs and launch conditions

1. Use the matching, prepared 1214 3.32 checkpoint (including the normalized Engram tensors,
   staged index, supplemental MTP weights, token map, vision tower and bias), matching external
   Engram tables and four 1,048,576-row RoPE tables. They are not in Git. The older 3.07 cache
   and a 3.32 cache built with `--no-dspark` are not substitutes.
2. Rebuild both TP2 caches with DSpark included and byte-check both. Our incremental conversion
   verified the old payload and the identical index prefix, then added 3,602 MTP entries
   (3,802,294,408 data bytes) per rank and **replaced** the index and footer. Do not append
   weights after an existing footer. The new slices were compared independently with the source
   and both complete files were read back. See [site notes](site/README.md) for the offline path.
3. Stage a separate pair, never overwrite the rollback copies. Populate and verify local
   manifests, config, runtime, launch scripts and guard first. Use `TF_DS_LONG_256=1` and
   `TF_DS_PAGE_EMBED=1` on **both** ranks. Unset the latter to disable paging; presence alone
   enables it. `DRAFTS=1`, `STREAMS=1`, `PARALLEL=1`, `GRAPHS=0`, `PREFILL_SPLIT=0`, `ROUND_ROWS=16`,
   `MODALITIES=text_image`, `CONTEXT=1046528`, same pool, 1 GiB prompt cache. The deployment
   used a 120 GiB HIP setting, not a system memory allocation, and a 4 GiB reserve.
4. Drain the queue and switch through a paired controller. Verify the processes, actual argv
   and runtime settings, `/health` (1,046,510 usable tokens), default drafts and accepted tokens,
   greedy off/on token equality, an image request, cache reuse, and pressure on both machines.
   Restore the old pair on safety alarms or any failed check. A 200 response alone is not proof.

## Limits and observations

* This follow-up changes the [runtime emergency floor](site/README.md#guard-follow-up) to
  3 GiB without changing the 4 GiB launch reserve or the independent pressure and fault checks.
  These are separate limits. This is not evidence that the entire context window fits under load.
* In the original short trial rank 0 reached 5.08 GiB available, about 1.08 GiB above the then
  4 GiB rollback threshold. The first
  startup triggered recovery for sustained swapping. Startup hints to release clean model file
  pages were added before retrying. The retry still wrote about 5.58 MiB to swap on rank 0.
  These hints are not a memory guarantee, and the full prompt cache was not stress-tested.
* This paged path is specific to TP2, one stream, no graph capture and a specific checkpoint
  layout (129,280 vocabulary entries, hidden size 5,120, block 5, noise token 128799). Smaller
  prefill batches and synchronous row reads can cost prompt throughput or cold-cache latency.
* [Eight short greedy runs](greedy-pairs.json) used 125 output tokens each, no prompt-cache hits,
  and two prompts, alternating order within each workload. Matched outputs agreed in all four pairs.
  Mean decode rates (off → on) were 29.3 → 73.6 tokens/s for code and 29.0 → 39.8 for prose.
  These are not end-to-end guarantees. The cached follow-up reused 2,048 tokens. Configuring
  the full window did not test a million-token prompt, arbitrary sampling or every tool workflow.
* The `ds-family-test` host suite passed 266 tests with eight skipped. Keep the source and site overlay
  separate from upstream upgrades and repeat the checks after every rebase.
