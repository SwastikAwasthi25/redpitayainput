"""Publish only the approved T3, Step88 and Step94 raw ADC handoff.

Run on the lab Windows laptop. Makes an isolated detached Git worktree;
never alters firmware, source CSVs or the existing worktree.
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys

URL = "https://github.com/SwastikAwasthi25/redpitayainput"
BASE = "docs/characterization"
T3 = BASE + "/2026-12-30/T3"
S88 = BASE + "/2026-12-21/Step88_IN4_raw"
S94 = BASE + "/2026-12-28/JTAG94_trigger_diagnostics"
RUN = "hw95b_T3_20261229_193243_852615"
JTAG = "hw94a_resume_20261228_170308_028656"
TONE = {f"{f}MHz_split{s}": 10 for f in (5,30) for s in range(3)}
TONE.update({"5MHz_direct_match_split1":10,"5MHz_direct_match_split2":10})
EXPECTED = dict(TONE, rf_off_before=20, rf_off_after=20,
                rf_off_restart_20261230_123458_019885=2)
# Filename suffix, measured extrema, source level evidence.
LEVELS = [
    ("1797855866456", -2996, 3063, "+3", "inferred; not independently confirmed"),
    ("1797855931124", -3785, 3843, "+5", "inferred; not independently confirmed"),
    ("1797856151846", -4781, 4817, "+7", "operator explicitly confirmed"),
    ("1797856269481", -5373, 5409, "+8", "inferred; not independently confirmed"),
]

def need(ok, msg):
    if not ok:
        raise RuntimeError("STOP_" + msg)

def git(repo, *args, raw=False):
    p = subprocess.run(["git","-C",str(repo),*args], stdout=subprocess.PIPE,
                       check=True)
    return p.stdout if raw else p.stdout.decode("utf-8").strip()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def checked_file(path, expected=None):
    data = path.read_bytes()
    need(bool(data), f"EMPTY {path}")
    digest = sha(data)
    if expected is not None:
        need(re.fullmatch(r"[0-9a-fA-F]{64}", expected) and digest == expected.lower(),
             f"HASH_MISMATCH {path}")
    return data, digest

def csv_bytes(rows, fields):
    import io
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")

def build(root, step88_dir, stage):
    files = {}
    counts = collections.Counter()
    def add(rel, data):
        need(rel not in files, "DUPLICATE_DEST " + rel)
        files[rel] = data
    accepted = stage / T3 / "T3_accepted_records.csv"
    with accepted.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    need(collections.Counter(r["condition"] for r in rows) == EXPECTED,"T3_INVENTORY")
    index = []
    seen = set()
    for r in rows:
        path = PureWindowsPath(r["path"])
        need(not path.is_absolute() and len(path.parts)==3 and
             path.parts[0]==RUN and ".." not in path.parts and
             re.fullmatch(r"pilot_ila[12]_\d+\.csv",path.name), "T3_PATH " + str(path))
        rel = path.as_posix()
        need(rel not in seen, "T3_DUPLICATE " + rel)
        seen.add(rel)
        data,digest = checked_file(root.joinpath(*path.parts),r["sha256"])
        dest = T3 + "/raw/" + rel
        add(dest,data)
        index.append(dict(condition=r["condition"],record=r["record"],
                          original_path=rel,published_path="raw/"+rel,sha256=digest))
        counts["T3_tone" if r["condition"] in TONE else "T3_RF_off"] += 1
    add(T3+"/raw/RAW_INDEX.csv", csv_bytes(index,list(index[0])))
    add(T3+"/raw/.gitattributes",b"*.csv -text\n")
    add(T3+"/raw/README.md",b"# Accepted T3 raw records\n\n80 RF-on records and 42 RF-off records. Use RAW_INDEX.csv and ../T3_accepted_records.csv to identify the physical condition. The original directory names are retained (some contain obsolete splitter labels); condition is authoritative, not directory names. Each raw CSV is SHA-256 checked against the accepted record table. Engineering characterization, not scientific signoff.\n")
    step88_rows = []
    for suffix,mn,mx,level,evidence in LEVELS:
        name = f"IN4_plus2dBm_{suffix}.csv"
        src = step88_dir / name
        data, digest = checked_file(src)
        reader = list(csv.reader(data.decode("utf-8-sig").splitlines()))
        need(len(reader)==4098 and len(reader[0])>6 and "adc_signed[3]" in reader[0][6]
             and reader[1][6].strip()=="SIGNED", "STEP88_FORMAT "+name)
        vals = [int(row[6]) for row in reader[2:]]
        need(min(vals)==mn and max(vals)==mx, "STEP88_EXTREMA "+name)
        add(S88+"/raw/"+name,data)
        step88_rows.append(dict(filename=name,reported_frequency_MHz="5.007",
                              generator_dBm_estimate=level,level_evidence=evidence,
                              min_code=mn,max_code=mx,peak_codes=(mx-mn)/2,
                              sha256=digest))
        counts["Step88"] += 1
    add(S88+"/capture_levels.csv",csv_bytes(step88_rows,list(step88_rows[0])))
    add(S88+"/.gitattributes",b"*.csv -text\n")
    add(S88+"/README.md",b"# Step88 IN4 raw level sweep\n\nFour original exports from December 21. The repeated +2 dBm filename label is not reliable. The +7 dBm point is operator-confirmed; +3, +5 and +8 dBm are estimates from the measured amplitude progression and not verified generator log values. Check capture_levels.csv before using these values in a quantitative source-level analysis. SHA-256 was computed at export; no historical Step88 digest is asserted.\n")
    for label in ("B_counter_250k","C_immediate_125k"):
        src = root / JTAG / label
        data,_ = checked_file(src/"manifest.json")
        entries = json.loads(data.decode("utf-8-sig"))
        names = {f"pilot_ila{i}_{j:02d}.csv" for i in (1,2) for j in range(1,11)}
        need(isinstance(entries,list) and len(entries)==20 and
             {x["file"] for x in entries}==names,"STEP94_INVENTORY "+label)
        for r in entries:
            raw,_ = checked_file(src/r["file"],r["sha256"])
            add(S94+"/"+label+"/"+r["file"],raw)
            counts["Step94"] += 1
        add(S94+"/"+label+"/manifest.json",data)
    add(S94+"/.gitattributes",b"*.csv -text\n*.json -text\n")
    add(S94+"/README.md",b"# Step94 JTAG trigger diagnostics\n\nRF off, all four inputs terminated; corrected_202 baseline. B: counter trigger 0x8000, 250 kHz JTAG, raw noise gate HOLD. C: immediate trigger, 125 kHz JTAG. Each has ten 4096-sample records per ILA. Original raw files verified against their capture manifests. Not T1/T3 signoff or evidence of cross-ILA physical time alignment.\n")
    need(counts=={"T3_tone":80,"T3_RF_off":42,"Step88":4,"Step94":40},"TOTAL_INVENTORY")
    return files,counts

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--step88-dir",type=Path,required=True)
    a=p.parse_args()
    origin=git(a.repo,"remote","get-url","origin")
    need(origin.rstrip("/").removesuffix(".git")==URL,"UNEXPECTED_ORIGIN")
    git(a.repo,"fetch","origin","main")
    stage=a.repo.parent/("ADC_Raw_Handoff_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    git(a.repo,"worktree","add","--detach",str(stage),"origin/main")
    print("PUBLISH_WORKTREE="+str(stage),flush=True)
    files,counts=build(a.root,a.step88_dir,stage)
    print("VERIFIED_RAW_COUNTS="+json.dumps(counts),flush=True)
    for rel,data in files.items():
        dst=stage/rel
        if dst.exists():
            need(dst.read_bytes()==data,"EXISTING_DIFFERENT_FILE "+rel)
    for rel,data in files.items():
        dst=stage/rel
        if not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(data)
    git(stage,"add","--",T3+"/raw",S88,S94)
    staged=set(git(stage,"diff","--cached","--name-only").splitlines())
    need(staged.issubset(files),"UNEXPECTED_STAGED_FILES")
    for rel,data in files.items():
        need(sha(git(stage,"show",":"+rel,raw=True))==sha(data),"STAGED_HASH "+rel)
    print("ALL_166_RAW_CSVS_VERIFIED_IN_GIT_INDEX",flush=True)
    if staged:
        git(stage,"commit","-m","data: publish verified T3, Step88 and Step94 raw ADC captures")
    commit=git(stage,"rev-parse","HEAD")
    print("LOCAL_COMMIT="+commit,flush=True)
    print(f'RETRY_IF_NETWORK_FAILS: git -C "{stage}" push --verbose --progress origin HEAD:main',flush=True)
    git(stage,"push","--verbose","--progress","origin","HEAD:main")
    remote=git(stage,"ls-remote","origin","refs/heads/main").split()[0]
    need(remote==commit,"REMOTE_HEAD_DIFFERS")
    print("RAW_HANDOFF_PUSH_VERIFIED="+commit)
    for rel in (T3,S88,S94):
        print(URL+"/tree/"+commit+"/"+rel)

if __name__=="__main__":
    main()
