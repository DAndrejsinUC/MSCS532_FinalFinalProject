import time
from statistics import mean


def make_matrix(n: int, m: int) -> list[list[int]]:
    """
    Create an n x m matrix stored as a list of lists.
    Each row is a separate list, but rows themselves are in a contiguous list.
    """
    return [[i * m + j for j in range(m)] for i in range(n)]


def sum_rows(mat: list[list[int]]) -> int:
    """
    Row-major traversal: for each row, walk through its elements.
    This matches how the inner lists are stored in memory.
    """
    total = 0
    n = len(mat)
    m = len(mat[0])

    for i in range(n):
        row = mat[i]          # grab the row once (good locality)
        for j in range(m):
            total += row[j]
    return total


def sum_cols(mat: list[list[int]]) -> int:
    """
    Column-major traversal: for each column, walk through all rows.
    This jumps between different inner lists on each step of the inner loop,
    which is much less cache-friendly.
    """
    total = 0
    n = len(mat)
    m = len(mat[0])

    for j in range(m):
        for i in range(n):
            total += mat[i][j]   # keep hopping between rows
    return total


def benchmark(n: int = 1000, m: int = 1000, repeats: int = 5) -> None:
    """
    Build an n x m matrix and benchmark row-major vs column-major traversal.
    Prints average timings and the speedup factor.
    """
    print(f"Building {n} x {m} matrix...")
    mat = make_matrix(n, m)

    # Warm up to avoid first-run overhead skewing results
    print("Warming up...")
    sum_rows(mat)
    sum_cols(mat)

    def time_func(func, label: str) -> float:
        times = []
        for _ in range(repeats):
            start = time.perf_counter()
            result = func(mat)
            end = time.perf_counter()
            times.append(end - start)
            # Prevent Python from optimizing away the computation
            if result == -1:  # this will never happen
                print("Ignore:", label)
        avg_time = mean(times)
        print(f"{label} average over {repeats} runs: {avg_time:.6f} seconds")
        return avg_time

    print("\nBenchmarking...")
    row_time = time_func(sum_rows, "Row-major traversal")
    col_time = time_func(sum_cols, "Column-major traversal")

    speedup = col_time / row_time if row_time > 0 else float("inf")
    print(f"\nSpeedup (column / row): {speedup:.2f}x")
    if speedup > 1.0:
        print("=> Row-major traversal is faster (better data locality).")
    else:
        print("=> Column-major traversal was not slower in this run (unusual; try larger n, m).")


if __name__ == "__main__":
    benchmark(n=2000, m=2000, repeats=5)
