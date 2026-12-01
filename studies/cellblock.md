---
title: cellblock sandbox evaluation
repo: https://github.com/sandeepvijayarao09/cellblock
area: Agent safety
status: partial
question: Does cellblock contain escape attempts and enforce resource limits at a start-up cost close to a plain process and Docker?
headline: Cold start, launch to first user instruction, is p50 0.86 ms and p99 1.24 ms over 1,000 runs, and 19 escape tests pass on aarch64 and x86_64 CI.
---

# cellblock sandbox evaluation

**What it is.** cellblock is a Rust sandbox runner for untrusted code, such as model-generated code. It uses seven Linux namespaces, a read-only root, cgroups v2 limits and a seccomp-bpf allowlist, and reports which limit stopped a run.

## Measured so far

All numbers below are taken from the [README](https://github.com/sandeepvijayarao09/cellblock/blob/main/README.md) and [bench/results-2026-11-05.md](https://github.com/sandeepvijayarao09/cellblock/blob/main/bench/results-2026-11-05.md). Raw samples are in [bench/](https://github.com/sandeepvijayarao09/cellblock/tree/main/bench), with the escape tests in [tests/escape.rs](https://github.com/sandeepvijayarao09/cellblock/blob/main/tests/escape.rs) and the benchmark in [src/bin/bench.rs](https://github.com/sandeepvijayarao09/cellblock/blob/main/src/bin/bench.rs).

**Escape tests.** 19 tests pass on aarch64 (5 times in a row, 4 threads) and in CI on x86_64. They are the 9 required attacks, 3 extra attacks, a run with seccomp off to check the other layers, and 6 tests of the limits, seccomp modes and reporting. The README says every attack is still blocked with `--seccomp off`.

**Cold start (1,000 runs each, sequential, 20 untimed warm-up runs, warm page cache).**

| Setting | Metric | p50 ms | p90 ms | p99 ms | max ms | mean ms |
|---|---|---|---|---|---|---|
| seccomp enforce (default) | launch to first user instruction | 0.86 | 0.96 | 1.24 | 1.48 | 0.88 |
| seccomp enforce (default) | launch to sandbox torn down | 1.07 | 1.18 | 1.51 | 2.18 | 1.09 |
| seccomp off | launch to first user instruction | 0.57 | 0.65 | 1.14 | 1.42 | 0.58 |
| seccomp off | launch to sandbox torn down | 0.76 | 0.85 | 1.39 | 1.60 | 0.78 |

The README gives the cost of the seccomp filter as +0.29 ms at p50.

**Resource limits.** A fork bomb is capped at `pids_peak=64`, with 97,214 forks refused in 2 s, and is killed at the timeout. The README example run with `--memory 64M` shows `exit=137`, `killed_by=memory.max`, `oom_kills=2`, `memory_peak_kb=65536`.

**Machine.** Apple M5 Pro (15 cores, 24 GB, macOS 26.6.2), running a Lima 2.2.1 VM (`vz`, 4 vCPUs, 8 GiB), Ubuntu 24.04, kernel 6.8.0-147-generic, aarch64.

## Eval plan

This section is a plan. None of it has been run.

**Question.** Does the sandbox block each class of escape and enforce each limit, and what does it cost compared with a plain process and Docker?

**1. Escape-attempt suite, pass rate by category.**
- Categories: filesystem (host file reads, symlinks, hardlinks, rootfs writes), privilege (setuid, nested user namespaces, mount), process (ptrace, fork bomb), network (raw sockets, any connection), terminal and environment (TIOCSTI, host environment leak).
- Report attempts blocked out of attempts per category, with the layer that blocked each one, not one overall figure.
- Add attacks the author did not write: a public list of container-escape techniques, and a fuzzer over the allowed syscalls, so the suite is not only tests written by the author of the filter.
- Run each attack 100 times per architecture (aarch64 and x86_64) to catch races. Report a 95% Wilson interval on the block rate. With 0 failures in 100 runs the upper bound is about 3.7%, so say that rather than "100%".
- Run with seccomp on and off to show which layer carries each category.

**2. Resource-limit enforcement.**
- For memory, pids, CPU, scratch size and timeout, run a payload that tries to exceed the limit at 0.5x, 1x and 2x the setting.
- Record peak usage versus limit, time to kill, and whether the report line names the correct cause. n = 100 per cell.
- Cover the gaps the README lists as out of scope (disk I/O, inode exhaustion) as expected-fail tests, so they are visible.

**3. Start-up and runtime overhead against baselines.**
- Arms: plain `fork`/`exec` of the same static binary, cellblock, and Docker (`docker run --rm` with matching memory, CPU and pids limits, image already pulled).
- Start-up: n = 1,000 per arm, interleaved in random order so drift hits all arms equally. Report p50, p90, p99, and a bootstrap 95% CI on p50 and p99 (10,000 resamples). Run a cold-cache variant as well as the warm-cache one already measured.
- Runtime: CPU-bound loop, file I/O in scratch, and a syscall-heavy loop, n = 30 per arm. Report mean slowdown versus the plain process with a 95% CI.
- Hardware: the same Apple M5 Pro and Lima VM as above, plus one bare-metal x86_64 Linux machine, with kernel, CPU model and governor recorded. Docker inside Lima is a nested setup, so the bare-metal run is needed for a fair comparison.

**4. Reproducibility.**
- One script that runs everything and writes raw CSVs and a results file with machine details.
- Pin the kernel, rootfs build and Docker version. Commit raw samples and the analysis code.

## Limits of what's measured

- There is no baseline. Start-up cost is reported for cellblock only, so it cannot yet be compared with a plain process or Docker.
- The escape tests are written by the same author as the sandbox. A pass count of 19 shows those 19 attacks are blocked, not that other attacks would be.
- The timing figures are percentiles and a mean from one VM on one machine. The repo gives no confidence intervals.
- The timings are warm-cache and sequential, and the README states that the 0.29 ms seccomp cost is not yet explained.
- Runtime overhead (CPU, I/O, syscalls after start-up) has not been measured.
- The README lists out of scope: kernel exploits through allowed syscalls, side channels, disk I/O limits and inode exhaustion.

[Source repo](https://github.com/sandeepvijayarao09/cellblock)
