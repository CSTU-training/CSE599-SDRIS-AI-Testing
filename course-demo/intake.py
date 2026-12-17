"""Local-only IST triage. No extraction, raw strings, paths or host identifiers in output."""
import json
import re
import sys
from collections import Counter
from pathlib import PurePosixPath
from zipfile import ZipFile

def inspect(path):
    with ZipFile(path) as z:
        def read(entry):
            with z.open(entry) as f:
                data = f.read(2_000_001)
            if len(data) > 2_000_000:
                raise ValueError("Review oversized status or summary locally")
            return data.decode(errors="replace")
        entries = z.infolist()
        statuses = [e for e in entries if e.filename.lower().endswith(".sts")]
        if len(statuses) != 1:
            raise ValueError("Select a single IST run with one status file")
        rows = {}
        ignored = 0
        for line in read(statuses[0]).splitlines():
            m = re.search(r':(\d+):([^=;]+)=(PASS|FAIL|SKIP);', line)
            if not m:
                ignored += int(bool(line.strip()))
                continue
            step, name, state = m.groups()
            if step in rows:
                raise ValueError("Duplicate step number. Review locally")
            rows[step] = (name, state)
        if not rows:
            raise ValueError("Unrecognized status file")
        checks = []
        for e in entries:
            p = PurePosixPath(e.filename)
            if p.name != "testlog.summary":
                continue
            match = re.fullmatch(r'(\d+)_SDR_CHK', p.parent.name)
            if not match:
                continue
            step = match[1]
            body = read(e)
            result = re.findall(r'(?mi)^TEST RESULT:.*?BMC_SENSOR_CHK\s+(PASS|FAIL)\s*$', body)
            state = rows.get(step, ("", "UNKNOWN"))
            checks.append(dict(step=int(step), summary=result[-1] if result else "UNKNOWN",
                               agrees=bool(result and state == ("SDR_CHK", result[-1])),
                               unavailable=bool(re.search(r'\[na\]\s+FAIL', body, re.I))))
        return dict(status_counts=dict(Counter(s for _, s in rows.values())),
                    unmatched_lines=ignored, failed_steps=[int(i) for i, (_, s) in rows.items() if s=="FAIL"],
                    sensor_checks=checks, root_cause="unconfirmed")

if __name__ == "__main__":
    for index, path in enumerate(sys.argv[1:], 1):
        print(json.dumps(dict(case=index, **inspect(path))))
