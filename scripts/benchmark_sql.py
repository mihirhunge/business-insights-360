"""
Time the naive and optimized P&L queries in sql/benchmark/ against each other.

Both queries must return the same numbers; the script checks that first.
Each query runs several times on one thread and the median time is reported,
so the result is repeatable on any machine (absolute times will differ).

Usage (after etl/etl.py):
    python scripts/benchmark_sql.py
"""
import statistics
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RUNS = 15


def timed(con, sql):
    times = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        rows = con.execute(sql).fetchall()
        times.append(time.perf_counter() - t0)
    return rows, statistics.median(times)


def main():
    con = duckdb.connect(str(ROOT / "warehouse" / "atliq.duckdb"), read_only=True)
    con.execute("set threads = 1")
    naive_sql = (ROOT / "sql/benchmark/naive_pnl.sql").read_text()
    fast_sql = (ROOT / "sql/benchmark/optimized_pnl.sql").read_text()

    naive_rows, naive_t = timed(con, naive_sql)
    fast_rows, fast_t = timed(con, fast_sql)

    assert len(naive_rows) == len(fast_rows), "row counts differ"
    for a, b in zip(naive_rows, fast_rows):
        assert a[:2] == b[:2] and all(abs(x - y) < 0.01 for x, y in zip(a[2:], b[2:])), (a, b)

    saved = 1 - fast_t / naive_t
    print(f"naive     {naive_t * 1000:8.1f} ms (median of {RUNS})")
    print(f"optimized {fast_t * 1000:8.1f} ms (median of {RUNS})")
    print(f"results match, runtime cut by {saved:.0%} ({naive_t / fast_t:.1f}x faster)")


if __name__ == "__main__":
    main()
