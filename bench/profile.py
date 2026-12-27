#!/usr/bin/env python3
"""Opens a large CSV file in Bloodsheet, edits it many times, and prints the time and the memory of each step.

    python3 bench/profile.py FILE.csv [path of the program]

The file itself does not change. The columns are those that bench/make_csv.py writes.
"""
import json, os, random, re, subprocess, sys, time

file = os.path.abspath(sys.argv[1])
app = sys.argv[2] if len(sys.argv) > 2 else "/Applications/Bloodsheet.app/Contents/MacOS/Bloodsheet"
only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
p = subprocess.Popen([app, "mcp", "--headless"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
number = 0


def send(method, params):
    global number
    number += 1
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": number, "method": method, "params": params}) + "\n")
    p.stdin.flush()
    line = p.stdout.readline()
    if not line: sys.exit(f"Bloodsheet stopped with {p.wait()}")
    return json.loads(line)


def memory():
    t = subprocess.run(["footprint", "-p", str(p.pid)], capture_output=True, text=True).stdout
    now = re.search(r"phys_footprint: ([\d.]+ \w+)", t)
    peak = re.search(r"phys_footprint_peak: ([\d.]+ \w+)", t)
    return (now[1] if now else "?"), (peak[1] if peak else "?")


def run(label, calls):
    if only and label not in only and label != "open": return
    times = []
    for name, args in calls:
        t = time.time()
        a = send("tools/call", {"name": name, "arguments": args})
        times.append(time.time() - t)
        r = a.get("result", a)
        if "error" in a or r.get("isError"): print("   ", name, args, json.dumps(a)[:300])
        global last
        last = r
    now, peak = memory()
    n = len(times)
    each = f"{sum(times) / n * 1000:9.1f} ms each, slowest {max(times) * 1000:.0f} ms" if n > 1 else f"{times[0] * 1000:9.0f} ms"
    print(f"{label:34} {n:5} × {each:42} memory {now:>8}, peak {peak:>8}", flush=True)


g = random.Random(5)
send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "bench", "version": "1"}})
run("open", [("open_document", {"path": file})])
used = json.loads(last["content"][0]["text"])["documents"][0]["sheets"][0]["used"]
rows = int(re.search(r"(\d+)$", used)[1])
print(f"    {rows:,} rows, {os.path.getsize(file) / 1e6:,.0f} MB, used {used}")


def somewhere(): return g.randrange(2, rows - 200)


run("read 200 rows anywhere", [("read_range", {"range": f"A{r}:F{r + 199}"}) for r in (somewhere() for _ in range(200))])
run("write cells anywhere", [("write_cells", {"start": f"B{somewhere()}", "rows": [[f"edit {k}", k], [None, 1.5]]}) for k in range(1000)])
run("format blocks", [("format_cells", {"range": f"B{r}:D{r + 50}", "bold": True}) for r in (somewhere() for _ in range(200))])
run("insert rows", [("insert_rows_or_columns", {"at": str(somewhere()), "count": 3}) for _ in range(100)])
run("delete rows", [("delete_rows_or_columns", {"at": str(somewhere()), "count": 3}) for _ in range(100)])
run("undo 200 steps", [("undo", {"steps": 1}) for _ in range(200)])
out = file + ".out.csv"
run("save", [("save_document", {"path": out, "overwrite": True})])
run("SUM of a column", [("write_cells", {"start": "H1", "rows": [["=SUM(C:C)"]]})])
run("edit under the SUM", [("write_cells", {"start": f"C{somewhere()}", "rows": [[k]]}) for k in range(3)])
run("clear the SUM", [("write_cells", {"start": "H1", "rows": [[""]]})])
run("format a column", [("format_cells", {"range": "D:D", "number_format": "#,##0.00"})])
run("find", [("find", {"text": "Name 77"})])
run("sort by a number", [("sort_range", {"by": [{"column": "D", "descending": True}]})])
run("read after the sort", [("read_range", {"range": f"A{r}:F{r + 199}"}) for r in (somewhere() for _ in range(100))])
run("write after the sort", [("write_cells", {"start": f"B{somewhere()}", "rows": [[f"edit {k}"]]}) for k in range(150)])
run("undo these edits", [("undo", {"steps": 150})])
run("undo the sort", [("undo", {"steps": 1})])
run("sort by a text", [("sort_range", {"by": [{"column": "B"}]})])
run("undo the text sort", [("undo", {"steps": 1})])
run("save with a new look", [("save_document", {"path": out, "overwrite": True})])
if os.path.exists(out): os.unlink(out)
# These need an entry of its own for each row, so they are for files that are not that long.
if rows < 5_000_000:
    run("filter", [("filter_rows", {"column": "B", "values": ["Name 7", "Name 8"]})])
    run("clear the filter", [("filter_rows", {"column": "B"})])
    run("undo both", [("undo", {"steps": 2})])
    run("replace", [("find", {"text": "Name 77", "replace": "N 77"})])
    run("insert a column", [("insert_rows_or_columns", {"at": "C", "count": 1})])
    run("delete a column", [("delete_rows_or_columns", {"at": "D", "count": 1})])
    run("undo them", [("undo", {"steps": 3})])
p.stdin.close()
p.wait()
