"""Every grammar's raw answer (words with traces, parses, errors, timeouts), so that a change to the counting never
needs the engines again. One file per unit, one gzip member per grammar, keyed by the grammar's XML."""
import gzip
import hashlib
import json
import os
import time
import zlib


class Raw:
    def __init__(self, directory, name, replay=False):
        os.makedirs(directory, exist_ok=True)
        self.path, self.replay, self.records = os.path.join(directory, name + ".jsonl.gz"), replay, {}
        if not os.path.exists(self.path):
            return
        try:
            with gzip.open(self.path, "rt") as f:
                for line in f:
                    r = json.loads(line)
                    self.records[r["key"]] = r
        except (EOFError, OSError, zlib.error, ValueError):  # a run stopped mid-write: keep what is whole
            with gzip.open(self.path, "wt") as f:
                f.writelines(json.dumps(r) + "\n" for r in self.records.values())

    def ask(self, xml, call):
        """The record {s: seconds the engines took, value} for this grammar, calling the engines only when it is not
        recorded. None: not recorded and replaying."""
        key = hashlib.sha1(xml.encode()).hexdigest()
        if key not in self.records:
            if self.replay:
                return None
            started = time.time()
            value = call()
            self.records[key] = dict(key=key, s=round(time.time() - started, 3), value=value)
            with gzip.open(self.path, "at") as f:
                f.write(json.dumps(self.records[key]) + "\n")
        return self.records[key]
