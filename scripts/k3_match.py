#!/usr/bin/env python3
"""Reproduce the K3 team-name join: kit-deal lineages against UCI winner teams.

Exact match is normalised equality; token match is the best Jaccard overlap with
any winning-team string at 0.6 or more. Prints only counts, no chart values.
"""
import csv
import re
import unicodedata


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = value.lower().replace("&", " and ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def tokens(value: str) -> set[str]:
    return set(norm(value).split())


def main() -> None:
    teams: list[str] = []
    with open("data/derived/kit-deals.csv", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["team"] not in teams:
                teams.append(row["team"])

    winners: set[str] = set()
    with open("data/derived/uci-road-race-years.csv", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["winner_team"].strip()
            if name and name != "NA":
                winners.add(name)

    exact = [team for team in teams if norm(team) in {norm(name) for name in winners}]
    jaccard = 0
    containment = 0
    for team in teams:
        a = tokens(team)
        best_j = 0.0
        best_c = 0.0
        for name in winners:
            b = tokens(name)
            best_j = max(best_j, len(a & b) / len(a | b))
            best_c = max(best_c, len(a & b) / len(a))
        jaccard += best_j >= 0.6
        containment += best_c >= 0.6

    print(f"kit-deal lineages: {len(teams)}")
    print(f"winning-team strings: {len(winners)}")
    print(f"exact matches: {len(exact)}")
    print(f"Jaccard >= 0.6: {jaccard}")
    print(f"containment >= 0.6: {containment}")
    print("exact teams:", ", ".join(exact))


if __name__ == "__main__":
    main()
