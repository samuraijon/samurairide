"""STATS19 2023: pedal-cycle casualties by age band and severity.

Source: Department for Transport, road safety open data (OGL v3), casualty table
2023. One row per casualty; casualty_type == 1 is a pedal cyclist.
Writes data/derived/cycling-casualties.csv.

The raw file is 11 MB and is fetched to data/raw/stats19, which is gitignored.
Pass a local path as argv[1] to avoid the download.
"""
import csv, sys, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data/raw/stats19"
URL = ("https://data.dft.gov.uk/road-accidents-safety-data/"
       "dft-road-casualty-statistics-casualty-2023.csv")
RAW = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RAW_DIR / "cas2023.csv"
OUT = pathlib.Path("data/derived/cycling-casualties.csv")

BANDS = [
    (0, 15, "0–15"), (16, 24, "16–24"), (25, 34, "25–34"), (35, 44, "35–44"),
    (45, 54, "45–54"), (55, 64, "55–64"), (65, 74, "65–74"), (75, 200, "75+"),
]
SEV = {"1": "fatal", "2": "serious", "3": "slight"}


def band(age):
    for lo, hi, label in BANDS:
        if lo <= age <= hi:
            return label
    return None


def main():
    if not RAW.exists():
        urllib.request.urlretrieve(URL, RAW)
    counts = {label: {"fatal": 0, "serious": 0, "slight": 0,
                      "male": 0, "female": 0} for _, _, label in BANDS}
    total = unknown_age = 0
    with RAW.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["casualty_type"] != "1":
                continue
            total += 1
            try:
                age = int(row["age_of_casualty"])
            except ValueError:
                unknown_age += 1
                continue
            label = band(age)
            if label is None:
                unknown_age += 1
                continue
            sev = SEV.get(row["casualty_severity"])
            if sev:
                counts[label][sev] += 1
            if row["sex_of_casualty"] == "1":
                counts[label]["male"] += 1
            elif row["sex_of_casualty"] == "2":
                counts[label]["female"] += 1

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["age_band", "fatal", "serious", "slight", "total", "male", "female"])
        for _, _, label in BANDS:
            c = counts[label]
            w.writerow([label, c["fatal"], c["serious"], c["slight"],
                        c["fatal"] + c["serious"] + c["slight"], c["male"], c["female"]])

    print(f"pedal-cycle casualties 2023: {total}, age unknown: {unknown_age}")
    for _, _, label in BANDS:
        c = counts[label]
        print(f"  {label:>6}  fatal {c['fatal']:>3}  serious {c['serious']:>5}  "
              f"slight {c['slight']:>5}  total {sum(c[k] for k in ('fatal','serious','slight')):>5}")


if __name__ == "__main__":
    main()
