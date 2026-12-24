"""Every grammar's raw answer (words with traces, parses, errors, timeouts), so that a change to the counting never
needs the engines again. One file per unit, one gzip member per grammar, keyed by the grammar's XML. Each record names
the engine binaries that answered; a record from other binaries, or from unnamed ones, is refused."""
import glob
import gzip
import hashlib
import json
import os
import time
import zlib


def engine_id(*binaries):
    """A hash of the engine binaries: each file named, and for a .dll every .dll beside it (the worker and the Machine
    DLLs it loads). None when one of them is not there."""
    total = hashlib.sha256()
    for binary in binaries:
        if not binary or not os.path.isfile(binary):
            return None
        files = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(binary)), "*.dll"))) if binary.endswith(".dll") else [binary]
        for path in files:
            with open(path, "rb") as f:
                total.update(f"{os.path.basename(path)} {hashlib.sha256(f.read()).hexdigest()}\n".encode())
    return total.hexdigest()


class Raw:
    def __init__(self, directory, name, engine, replay=False):
        """engine: engine_id of the binaries in use; None is allowed only when replaying, which calls none."""
        if engine is None and not replay:
            raise SystemExit("an engine binary is missing, so its answers could not be identified")
        self.engine = engine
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
        for r in self.records.values():
            if not r.get("engine"):
                raise SystemExit(f"{self.path}: a record does not say which engine binaries answered, so it cannot be used; "
                                 "delete the file to run its grammars again")
            if engine and r["engine"] != engine:
                raise SystemExit(f"{self.path}: recorded from other engine binaries (recorded {r['engine'][:12]}, "
                                 f"now {engine[:12]}); run into another --out, or delete <out>/raw to run again")

    def ask(self, xml, call):
        """The record {s: seconds the engines took, value} for this grammar, calling the engines only when it is not
        recorded. None: not recorded and replaying."""
        key = hashlib.sha1(xml.encode()).hexdigest()
        if key not in self.records:
            if self.replay:
                return None
            started = time.time()
            value = call()
            self.records[key] = dict(key=key, engine=self.engine, s=round(time.time() - started, 3), value=value)
            with gzip.open(self.path, "at") as f:
                f.write(json.dumps(self.records[key]) + "\n")
        return self.records[key]
