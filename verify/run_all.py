"""Run every laboratory and referee script and compare its output to the
pinned expectation in verify/expected/.  Any drift, any nonzero exit, and
any missing expectation is a FAILURE and exits nonzero.

Every script here is deterministic (fixed seeds), so the pinned output is
the evidence.  These are adversarial passes: a reported FAIL count inside a
script is a FINDING, and pinning it is what stops a finding changing in
silence.  Refresh a pin deliberately with:  python run_all.py --bless
"""
import io, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = os.path.join(HERE, "expected")

SCRIPTS = [
    ("floor-lab", "run_task1.py"),
    ("floor-lab", "run_task2.py"),
    ("floor-lab", "run_task3.py"),
    ("floor-lab", "run_task4.py"),
    ("floor-lab", "run_task5_checks.py"),
    ("floor-lab", "run_task6_soundness.py"),
    ("referee", "item1.py"),
    ("referee", "item2.py"),
    ("referee", "item3.py"),
    ("referee", "item3b.py"),
    ("referee", "item4.py"),
]


def run(d, script):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-u", script], cwd=os.path.join(HERE, d),
                       capture_output=True, text=True, env=env)
    out = (p.stdout + p.stderr).replace(chr(13) + chr(10), chr(10))
    return p.returncode, out


def main():
    bless = "--bless" in sys.argv
    if not os.path.isdir(EXPECTED):
        os.makedirs(EXPECTED)
    failures = []
    for d, script in SCRIPTS:
        name = d + "_" + script.replace(".py", "") + ".txt"
        path = os.path.join(EXPECTED, name)
        code, out = run(d, script)
        if bless:
            io.open(path, "w", encoding="utf-8", newline=chr(10)).write(out)
            print("BLESSED  " + d + "/" + script + "  (exit " + str(code) + ")")
            continue
        if code != 0:
            failures.append(d + "/" + script + ": exited " + str(code))
            print("FAIL     " + d + "/" + script + "  (exit " + str(code) + ")")
            continue
        if not os.path.exists(path):
            failures.append(d + "/" + script + ": no pinned expectation")
            print("MISSING  " + d + "/" + script)
            continue
        want = io.open(path, encoding="utf-8", newline=chr(10)).read()
        want = want.replace(chr(13) + chr(10), chr(10))   # survive a CRLF checkout
        if out != want:
            failures.append(d + "/" + script + ": output drifted")
            print("DRIFT    " + d + "/" + script)
            import difflib
            diff = list(difflib.unified_diff(want.splitlines(), out.splitlines(),
                                             "expected", "got", lineterm=""))
            for line in diff[:40]:
                print("    " + line)
        else:
            print("ok       " + d + "/" + script)
    if bless:
        print("")
        print("expectations refreshed -- review the diff before committing")
        return 0
    print("")
    if failures:
        print("SUITE FAILED:")
        for f in failures:
            print("   " + f)
        return 1
    print("SUITE OK -- " + str(len(SCRIPTS)) + " scripts reproduced their pinned output.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
