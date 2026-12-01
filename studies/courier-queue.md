---
title: Courier Queue durability and throughput
repo: https://github.com/sandeepvijayarao09/courier-queue
area: Systems
status: partial
question: How much throughput does Courier keep when every job is made durable, and does it lose or duplicate jobs under crashes and partitions, compared with an established queue?
headline: Write-ahead log with fsync every 256 records reached 26.7-28.1 K jobs/sec on an Apple M5 Pro laptop, against 152-162 jobs/sec with fsync on every record (no baseline queue compared).
---

# Courier Queue durability and throughput

**What it is.** Courier is a single-node job queue in plain Java 21 with leases, exponential backoff retries with jitter, a dead-letter queue and a checksummed write-ahead log. An optional `courier-kafka` module publishes each state change to a Kafka topic and builds a read model from it.

## Measured so far

All numbers below come from the repo README. The repo has no separate results or benchmark report file. Benchmark code is in [Bench.java](https://github.com/sandeepvijayarao09/courier-queue/blob/main/src/main/java/io/github/sandeepvijayarao09/courier/Bench.java).

**Throughput** (`gradle bench`, 4 producer threads, 8 workers, timed until every job is acked; Apple M5 Pro laptop, 15 cores, JDK 21, internal SSD; "taken from three runs"):

| Mode | Jobs | Jobs/sec |
|---|---:|---:|
| In memory | 200,000 | 1.50-1.64 M |
| Write-ahead log, fsync every 256 records | 200,000 | 26.7-28.1 K |
| Write-ahead log, fsync every record | 5,000 | 152-162 |

- The README says batching fsyncs raises durable throughput "more than 160x".
- Each job writes two log records (enqueue and ack).

**End to end with Kafka** (`KafkaIntegrationTest`, real single-node broker in Docker, 10,000 jobs, durable queue with fsync every 256 records, 8 workers failing about one delivery in five, 6-partition topic):
- 6 runs on the same laptop, about 22,400 events per run, 36.8K-42.3K events/s.
- Every run checked that the broker confirmed every event, that the view matched the queue's counts for acked, retried and dead jobs, and that no sequence numbers were missing.

**Correctness tests** (counts as stated in the README):
- 39 JUnit 5 tests on the core, 16 on `courier-kafka` (no broker needed), plus 2 integration tests against Kafka.
- [ConcurrencyStressTest](https://github.com/sandeepvijayarao09/courier-queue/blob/main/src/test/java/io/github/sandeepvijayarao09/courier/ConcurrencyStressTest.java): 4 producers and 8 consumers move 20,000 jobs, consumers randomly nack or drop leases, and the test asserts every job is acked exactly once.
- [RecoveryTest](https://github.com/sandeepvijayarao09/courier-queue/blob/main/src/test/java/io/github/sandeepvijayarao09/courier/RecoveryTest.java): crash and replay, torn-tail truncation, CRC corruption, compaction, payloads over 64 KB.
- `MinHeapTest` compares the heap against `PriorityQueue` over 100,000 random operations.

## Eval plan

This section is a plan. Nothing in it has been run.

**Question.** What does durability cost in throughput and tail latency compared with a baseline, and how many jobs are lost or duplicated when the process or network fails?

**1. Throughput and latency against a baseline**
- Baselines: an in-process `LinkedBlockingQueue` (ceiling), SQLite-backed queue (single-node durable), and Redis with `appendfsync` set to match each Courier sync mode. Pick one durable baseline per fsync setting so the comparison is like for like.
- Hardware: record CPU model, core count, RAM, disk model, OS and JDK build. Run on the M5 Pro laptop and one fixed cloud instance (for example a named EC2 type with local NVMe), so results are not laptop-only.
- Workload: the existing 4 producers and 8 workers, plus a sweep over producer count (1, 4, 16) and payload size (100 B, 1 KB, 64 KB).
- Metrics: jobs/sec, and p50, p99 and p99.9 of enqueue-to-ack latency, measured with HdrHistogram under a fixed arrival rate (open loop) to avoid coordinated omission.
- Method: JMH-style warm-up, then at least 10 repetitions per cell, fresh JVM per repetition, report median with a 95% bootstrap confidence interval.

**2. Delivery guarantees under fault injection**
- Faults: kill -9 the process mid-lease, mid-append (torn log write), and during compaction; power-cut proxy using a disk-level fsync-drop tool for the `BATCH` policy; for the Kafka path, partition the broker with a network fault proxy and restart the broker.
- Method: enqueue N jobs with unique ids (N = 100,000), run consumers that record every handled id durably, inject the fault at random points, restart, drain, then compare.
- Outcome measures: lost jobs (acked by enqueue but never handled), duplicated deliveries (handled more than once), and jobs stuck in flight. Expected from the design notes: zero lost on process crash, duplicates allowed (at-least-once), up to one batch lost on power cut with `BATCH`. The test checks these expectations rather than assuming them.
- Repetitions: at least 50 injected faults per fault type; report counts per run and a 95% interval on the loss and duplicate rates (rule of three if zero are observed).

**3. Retry and backoff behaviour**
- Handlers fail with a fixed probability (10%, 50%, 90%). Record the delay between attempts and compare against the configured exponential schedule with jitter and its cap.
- Check that the attempt count matches `maxAttempts` before dead-lettering, and that `redrive` restores a full attempt budget.
- Measure the retry-storm effect: time to drain 100,000 jobs with and without jitter.

**4. Reproducibility**
- One script that builds, runs every experiment and writes raw CSV plus a `results.md`. Pin the JDK and Gradle versions, the Docker image tags and the random seeds, and commit the raw data.

## Limits of what's measured

- No baseline queue is compared, so the throughput numbers say nothing about how Courier ranks against other systems.
- All measurements come from one laptop. The README reports ranges from three runs (six for the Kafka run) but no confidence intervals, and it reports no latency percentiles.
- Throughput is measured as total jobs divided by time, so it does not show tail latency.
- Crash safety is tested by unit tests (replay, torn tail, corruption, a stress test with dropped leases). There is no measured count of lost or duplicated jobs under real process kills, power loss or network partitions.
- The README states a power cut can lose up to one batch of unsynced records. That is a design statement, not a measurement.
- The fsync-every-record mode was run with only 5,000 jobs, a different size from the other two modes.

[Source repo](https://github.com/sandeepvijayarao09/courier-queue)
