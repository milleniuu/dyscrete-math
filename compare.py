"""Порівняння алгоритмів перефарбування графа: greedy, backtracking, brute.

Запуск:
    python compare.py                 # усі експерименти, стандартні параметри
    python compare.py --trials 50     # більше графів на кожну точку
    python compare.py --seed 7        # інше зерно генератора
    python compare.py --csv out.csv   # додатково зберегти сирі результати

Експерименти:
    1. Якість відповідей на малих графах (n <= 12), де brute_force дає
       еталон: скільки разів кожен алгоритм відповів правильно, скільки
       разів помилково сказав "неможливо", чи всі розфарбування валідні.
    2. Вплив щільності графа (середнього степеня) на успіх і час.
    3. Масштабування за n: медіанний час і кількість викликів.
       3a - "складні" графи (сер. степінь 2) до n = 200: тут видно
            експоненційний ріст бектрекінгу; запуски довші за --timeout
            перериваються і рахуються як таймаути.
       3b - розріджені графи (сер. степінь 0.8, дрібні компоненти) до
            n = 2000: бектрекінг працює майже лінійно, бо розв'язує кожну
            компоненту окремо.
       brute_force - лише до n = 20 (2^n комбінацій).
"""
import argparse
import csv
import multiprocessing
import random
import statistics
import time

from recoloring import ALGORITHMS, is_valid

ORDER = ["greedy", "backtracking", "brute"]
BRUTE_MAX_N = 20 


def random_graph(
    n: int, avg_degree: float, rng: random.Random
) -> tuple[list[list[int]], list[tuple[int, int]], list[int]]:
    """Випадковий граф G(n, p) з p = avg_degree / (n - 1) та випадкові
    початкові кольори. Повертає (adj, edges, colors)."""
    p = avg_degree / (n - 1) if n > 1 else 0.0
    adj: list[list[int]] = [[] for _ in range(n)]
    edges: list[tuple[int, int]] = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                adj[u].append(v)
                adj[v].append(u)
                edges.append((u, v))
    colors = [rng.randint(0, 2) for _ in range(n)]
    return adj, edges, colors


def run(name, n, adj, edges, colors) -> dict:
    """Запустити один алгоритм, заміряти час і перевірити результат."""
    start = time.perf_counter()
    result, calls = ALGORITHMS[name](n, adj, colors)
    elapsed = time.perf_counter() - start
    return {
        "algo": name,
        "found": result is not None,
        "valid": result is None or is_valid(colors, result, edges),
        "calls": calls,
        "time_ms": elapsed * 1000,
    }


def print_table(title: str, header: list[str], rows: list[list]) -> None:
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)]
    line = "-+-".join("-" * w for w in widths)
    print(f"\n{title}\n{'=' * len(title)}")
    print(" | ".join(h.ljust(w) for h, w in zip(header, widths)))
    print(line)
    for r in rows:
        print(" | ".join(str(x).rjust(w) for x, w in zip(r, widths)))


def fmt_ms(x: float) -> str:
    return f"{x:.3f}" if x < 100 else f"{x:.0f}"


def experiment_quality(rng, trials, log) -> None:
    """Малі графи: brute_force - еталон, бо перебирає все."""
    stats = {a: {"ok": 0, "false_none": 0, "invalid": 0} for a in ORDER}
    solvable = total = 0
    for n in range(3, 13):
        for deg in (1.5, 2.5, 3.5, 4.5):
            for _ in range(trials):
                adj, edges, colors = random_graph(n, deg, rng)
                res = {a: run(a, n, adj, edges, colors) for a in ORDER}
                truth = res["brute"]["found"]
                total += 1
                solvable += truth
                for a, r in res.items():
                    log.append({"experiment": "quality", "n": n,
                                "avg_degree": deg, **r})
                    if not r["valid"]:
                        stats[a]["invalid"] += 1
                    if r["found"] == truth:
                        stats[a]["ok"] += 1
                    elif truth and not r["found"]:
                        stats[a]["false_none"] += 1

    rows = [[a, f"{s['ok']}/{total}", f"{100 * s['ok'] / total:.1f}%",
             s["false_none"], s["invalid"]] for a, s in stats.items()]
    print_table(
        f"1. Якість відповідей (n = 3..12, графів: {total}, "
        f"з них мають розв'язок: {solvable})",
        ["алгоритм", "правильно", "точність", "хибне 'неможливо'",
         "невалідних"],
        rows,
    )


def experiment_density(rng, trials, log) -> None:
    """Фіксоване n, змінюємо середній степінь."""
    n = 16
    rows = []
    for deg in (1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
        agg = {a: {"found": 0, "time": 0.0, "calls": 0} for a in ORDER}
        for _ in range(trials):
            adj, edges, colors = random_graph(n, deg, rng)
            for a in ORDER:
                r = run(a, n, adj, edges, colors)
                log.append({"experiment": "density", "n": n,
                            "avg_degree": deg, **r})
                agg[a]["found"] += r["found"]
                agg[a]["time"] += r["time_ms"]
                agg[a]["calls"] += r["calls"]
        row = [deg]
        for a in ORDER:
            row += [f"{100 * agg[a]['found'] / trials:.0f}%",
                    fmt_ms(agg[a]["time"] / trials)]
        rows.append(row)
    header = ["сер. степінь"]
    for a in ORDER:
        header += [f"{a}: знайдено", f"{a}: мс"]
    print_table(f"2. Вплив щільності (n = {n}, графів на точку: {trials})",
                header, rows)


def run_with_timeout(pool, timeout, name, n, adj, edges, colors):
    """Запустити алгоритм в окремому процесі (pool) з лімітом часу.

    Бектрекінг і повний перебір у гіршому випадку експоненційні, тож на
    великих графах вони можуть працювати годинами. Звичайний виклик функції
    перервати не можна, а процес - можна: якщо алгоритм не вклався в
    timeout секунд, процес вбивається і створюється новий.

    Повертає (результат, pool) - pool повертаємо, бо після таймауту
    це вже новий пул, і далі треба працювати з ним."""
    job = pool.apply_async(run, (name, n, adj, edges, colors))
    try:
        result = job.get(timeout)
        result["timeout"] = False
        return result, pool
    except multiprocessing.TimeoutError:
        pool.terminate()                     
        pool = multiprocessing.Pool(1)
        result = {"algo": name, "found": None, "valid": True, "calls": None,
                  "time_ms": timeout * 1000, "timeout": True}
        return result, pool


def scaling_table(title, sizes, deg, rng, trials, pool, timeout, log, tag):
    """Медіанний час і кількість calls для кожного n; таймаути окремо.
    Повертає pool (він міг замінитися після таймауту)."""
    rows = []
    for n in sizes:
        algos = [a for a in ORDER if a != "brute" or n <= BRUTE_MAX_N]
        res: dict[str, list[dict]] = {a: [] for a in algos}
        for _ in range(trials):
            adj, edges, colors = random_graph(n, deg, rng)
            for a in algos:
                r, pool = run_with_timeout(pool, timeout, a, n, adj, edges, colors)
                log.append({"experiment": tag, "n": n, "avg_degree": deg, **r})
                res[a].append(r)
        row = [n]
        for a in ORDER:
            if a not in res:
                row += ["-", "-", "-"]
                continue
            done = [r for r in res[a] if not r["timeout"]]
            timeouts = len(res[a]) - len(done)
            if done:
                row += [fmt_ms(statistics.median(r["time_ms"] for r in done)),
                        f"{statistics.median(r['calls'] for r in done):.0f}"]
            else:
                row += ["-", "-"]
            row.append(timeouts)
        rows.append(row)
    header = ["n"]
    for a in ORDER:
        header += [f"{a}: мс", f"{a}: calls", f"{a}: таймаути"]
    print_table(title, header, rows)
    return pool


def experiment_scaling(rng, trials, log, timeout) -> None:
    """Зростання n: щільні ("складні") і розріджені графи."""
    pool = multiprocessing.Pool(1)     
    try:
        pool = scaling_table(
            f"3a. Масштабування, сер. степінь 2.0 (графів на точку: {trials}; "
            f"медіани; ліміт {timeout} с; brute лише до n = {BRUTE_MAX_N})",
            [5, 10, 15, 20, 30, 50, 75, 100, 150, 200],
            2.0, rng, trials, pool, timeout, log, "scaling_dense",
        )
        pool = scaling_table(
            f"3b. Масштабування, розріджені графи, сер. степінь 0.8 "
            f"(дрібні компоненти; графів на точку: {trials})",
            [10, 20, 100, 500, 1000, 2000],
            0.8, rng, trials, pool, timeout, log, "scaling_sparse",
        )
    finally:
        pool.terminate()               


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trials", type=int, default=20,
                        help="кількість випадкових графів на кожну точку")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=float, default=2.0,
                        help="ліміт часу (с) на один запуск у масштабуванні")
    parser.add_argument("--csv", help="файл для сирих результатів")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    log: list[dict] = []
    experiment_quality(rng, args.trials, log)
    experiment_density(rng, args.trials, log)
    experiment_scaling(rng, max(1, args.trials // 4), log, args.timeout)

    if args.csv:
        fields = list(dict.fromkeys(k for row in log for k in row))
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(log)
        print(f"\nСирі результати збережено у {args.csv}")


if __name__ == "__main__":
    main()
