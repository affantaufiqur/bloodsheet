#!/usr/bin/env python3
"""Writes a CSV file to test with: python3 bench/make_csv.py ROWS FILE.csv

100 million rows take 5.9 GB and about two minutes.
"""
import sys

rows, path = int(sys.argv[1]), sys.argv[2]
prices = [f"{(i * 7919 % 100000) / 100:.2f}" for i in range(10007)]
days = [f"2024-{i % 12 + 1:02d}-{i % 28 + 1:02d}" for i in range(84)]
with open(path, "w", buffering=1 << 20) as out:
    out.write("id,name,qty,price,day,note\n")
    for start in range(0, rows, 10000):
        out.write("".join(
            f"{i},Name {i % 5000},{i * 37 % 1000},{prices[i % 10007]},{days[i % 84]},some text {i}\n"
            for i in range(start, min(start + 10000, rows))))
