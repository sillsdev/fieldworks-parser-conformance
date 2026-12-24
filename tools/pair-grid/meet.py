"""Where the steps of one generated word acted, and which meeting places that makes. Positions are followed through the
rule chain: every node keeps an id, a deleted node stays in the shape (token "~x"), "+" is a boundary."""
import difflib
import itertools

from steps import STEPS


def base(t):
    return t.lstrip("~")


def alive(t):
    return t != "+" and not t.startswith("~")


def neighbours(tokens, i, j):
    """Indices of the nearest live segments before i and after j."""
    left = next((k for k in range(i - 1, -1, -1) if alive(tokens[k])), None)
    right = next((k for k in range(j + 1, len(tokens)) if alive(tokens[k])), None)
    return left, right


class Trace:
    def __init__(self, reading, config):
        self.rules = {r["name"]: r for r in config["phon"]}
        self.shapes = dict(config["morph"])
        steps = reading["steps"]
        self.ids = list(range(len(steps[0]["in"]))) if steps else []
        self.tok = list(steps[0]["in"]) if steps else []
        self.next = len(self.ids)
        self.apps = []
        for s in steps:
            self._apply(s)

    def _new(self):
        self.next += 1
        return self.next

    def _apply(self, step):
        name, tin, tout = step["rule"], step["in"], step["out"]
        if tin != self.tok:  # align what the chain holds with what this rule was given
            ids = [None] * len(tin)
            for a, b, n in difflib.SequenceMatcher(None, [base(t) for t in self.tok], [base(t) for t in tin], autojunk=False).get_matching_blocks():
                ids[b:b + n] = self.ids[a:a + n]
            self.ids = [i if i is not None else self._new() for i in ids]
        iin = list(self.ids)
        changed, inserted, parts = [], [], None
        rule = self.rules.get(name)
        if rule is not None and len(tin) == len(tout):
            changed = [i for i in range(len(tin)) if tin[i] != tout[i]]
            out = list(iin)
            if rule["kind"] == "metathesis":
                pool = list(changed)
                for i in changed:
                    j = next((k for k in pool if base(tin[k]) == base(tout[i])), None)
                    if j is not None:
                        out[i] = iin[j]
                        pool.remove(j)
        else:
            a, b = (tin, tout) if rule is not None else ([base(t) for t in tin], [base(t) for t in tout])
            out = [None] * len(tout)
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                for k in range(j2 - j1):
                    if op != "insert" and i1 + k < i2:
                        out[j1 + k] = iin[i1 + k]
                        if op == "replace":
                            changed.append(i1 + k)
                    else:
                        out[j1 + k] = self._new()
                        inserted.append(j1 + k)
        touched = {out[j] for j in inserted} | {iin[i] for i in changed}
        if rule is None:
            what, arg = self.shapes[name].split(":")
            new = {out[j] for j in inserted}
            old = [i for i, t in zip(iin, tin) if t != "+"]
            if what == "cmp":
                parts = (set(old), {out[j] for j in inserted if tout[j] != "+"})
            elif what == "inf":
                first = min(inserted, default=len(tout))
                parts = (set(out[:first]), {i for j, i in enumerate(out) if j > first and i not in new})
            elif what == "red" and old:
                source = set(old) if arg == "full" else {old[0]} if arg == "first" else {old[-1]}
                parts = (source, {out[j] for j in inserted if tout[j] != "+"})
                touched |= source
        self.apps.append(dict(rule=name, iin=iin, tin=tin, tout=tout, changed=changed, inserted=inserted,
                              touched=touched, parts=parts, sub=step.get("sub")))
        self.ids, self.tok = out, list(tout)

    # ---- per application ------------------------------------------------------------------------------------
    def env_nodes(self, app, positions):
        """Ids of the live sounds a rewrite rule's environment looks at, beside the given input positions."""
        rule = self.rules.get(app["rule"])
        found = set()
        if rule is None or rule["kind"] == "metathesis" or not positions:
            return found
        left, right = neighbours(app["tin"], min(positions), max(positions))
        if any(l not in (None, "#") for _, l, _r in rule["subs"]) and left is not None:
            found.add(app["iin"][left])
        if any(r not in (None, "#") for _, _l, r in rule["subs"]) and right is not None:
            found.add(app["iin"][right])
        return found

    def targets(self, app):
        """Input positions a rule acted on, one list per place it acted."""
        if app["changed"]:
            width = max(1, len(self.rules[app["rule"]].get("lhs", [1]))) if app["rule"] in self.rules else 1
            blocks = [app["changed"][i:i + width] for i in range(0, len(app["changed"]), width)]
            return blocks
        return []


def insert_env(trace, app):
    rule = trace.rules.get(app["rule"])
    found = set()
    if rule is None or rule["kind"] == "metathesis":
        return found
    for j in app["inserted"]:
        # the input position the new sound went in before
        before = j - sum(1 for k in app["inserted"] if k < j)
        left, right = neighbours(app["tin"], before, before - 1)
        if any(l not in (None, "#") for _, l, _r in rule["subs"]) and left is not None:
            found.add(app["iin"][left])
        if any(r not in (None, "#") for _, _l, r in rule["subs"]) and right is not None:
            found.add(app["iin"][right])
    return found


def env_of(trace, app):
    found = insert_env(trace, app)
    for block in trace.targets(app):
        found |= trace.env_nodes(app, block)
    return found


def relations(trace, one, two, letters):
    """The meeting places of two steps. one/two: {letter, touched, env, parts}; one was applied first."""
    pos = {i: k for k, i in enumerate(trace.ids)}
    dead = {i for i, t in zip(trace.ids, trace.tok) if not alive(t)}
    t1 = sorted(pos[i] for i in one["touched"] if i in pos)
    t2 = sorted(pos[i] for i in two["touched"] if i in pos)
    out = set()
    if not t1 or not t2:
        return out
    if one["touched"] & two["touched"]:
        out.add("overlap")
    if (one["env"] & two["touched"]) or (two["env"] & one["touched"]):
        out.add("beside")
    if STEPS[letters[0]]["gap"] and STEPS[letters[1]]["gap"] and "overlap" not in out:
        either = one["touched"] | two["touched"]
        for a, b in itertools.product(t1, t2):
            if all(trace.ids[k] in dead or trace.ids[k] in either for k in range(min(a, b) + 1, max(a, b))):
                out.add("same")
                break
    for part_step, other in ((one, two), (two, one)):
        letter, parts = part_step["letter"], part_step["parts"]
        o = [pos[i] for i in other["touched"] - part_step["touched"] if i in pos]
        if letter in ("S", "C"):
            own = [pos[i] for i in part_step["touched"] if i in pos]
            if len(own) >= 2 and any(min(own) < x < max(own) for x in o):
                out.add("inside")
        elif parts:
            a, b = ([pos[i] for i in p if i in pos] for p in parts)
            if a and b:
                if min(a) > min(b):
                    a, b = b, a
                o = [pos[i] for i in other["touched"] if i in pos]
                if any(max(a) <= x <= min(b) for x in o):
                    out.add("inside")
    return out


def _holds(sub, tokens, block):
    _, left, right = sub
    l, r = neighbours(tokens, min(block), max(block))
    ok_left = left is None or (l is None if left == "#" else l is not None and base(tokens[l]) == left)
    ok_right = right is None or (r is None if right == "#" else r is not None and base(tokens[r]) == right)
    return ok_left and ok_right


def meetings(reading, config, unit):
    """The set of (first letter, second letter, place) this word realises, and how many of the steps applied."""
    a, _, b, _, group = unit
    trace = Trace(reading, config)
    found = set()
    if group == "self":
        applied = 0
        for app in trace.apps:
            if app["rule"] != "P1" or not app["touched"]:
                continue
            applied = 1
            rule = trace.rules["P1"]
            if rule["kind"] == "metathesis":
                if len(app["changed"]) >= 3:
                    found.add((a, a, "overlap"))
                    found.add((a, a, "beside"))
                continue
            blocks = trace.targets(app) or [[j] for j in app["inserted"]]
            steps = []
            for block in blocks:
                ins = not app["changed"]
                touched = {trace.ids[block[0]]} if ins else {app["iin"][i] for i in block}
                env = insert_env(trace, app) if ins else trace.env_nodes(app, block)
                steps.append(dict(letter=a, touched=touched, env=env, parts=None))
            for x, y in itertools.combinations(steps, 2):
                found |= {(a, a, p) for p in relations(trace, x, y, (a, a)) if p in ("same", "beside")}
            width = len(rule["lhs"])
            if width > 1:
                live = [i for i, t in enumerate(app["tin"]) if alive(t)]
                hits = [set(live[k:k + width]) for k in range(len(live) - width + 1)
                        if [base(app["tin"][i]) for i in live[k:k + width]] == rule["lhs"]]
                if any(x & y and (x | y) <= set(app["changed"]) for x, y in itertools.combinations(hits, 2)):
                    found.add((a, a, "overlap"))
        return found, applied
    if group == "one":
        applied = 0
        for app in trace.apps:
            if app["rule"] != "P1" or not app["changed"] and not app["inserted"]:
                continue
            rule = trace.rules["P1"]
            per = [dict(letter=x, touched=set(), env=set(), parts=None) for x in (a, b)]
            if not rule["lhs"]:
                for j, i in zip(app["inserted"], [None] * len(app["inserted"])):
                    k = 0 if base(app["tout"][j]) == rule["subs"][0][0][0] else 1
                    per[k]["touched"].add(trace.ids[j] if len(trace.ids) == len(app["tout"]) else j)
                    per[k]["env"] |= insert_env(trace, app)
            else:
                for block in trace.targets(app):
                    deleted = app["tout"][block[0]].startswith("~")
                    fits = [k for k, sub in enumerate(rule["subs"]) if (not sub[0]) == deleted
                            and (deleted or sub[0][0] == base(app["tout"][block[0]]))]
                    k = next((k for k in fits if _holds(rule["subs"][k], app["tin"], block)
                              or _holds(rule["subs"][k], app["tout"], block)), fits[0] if fits else None)
                    if k is None:
                        continue
                    per[k]["touched"] |= {app["iin"][i] for i in block}
                    per[k]["env"] |= trace.env_nodes(app, block)
            applied = sum(bool(p["touched"]) for p in per)
            if applied == 2:
                found |= {(a, b, p) for p in relations(trace, per[0], per[1], (a, b))}
        return found, applied
    names = config["steps"]
    letter = {names[0]: a, names[1]: b}
    if "M1" in names and "M2" in names:
        letter = {"M1": a, "M2": b}
    applied = {}
    for index, app in enumerate(trace.apps):
        if app["rule"] in letter and app["touched"]:
            applied.setdefault(app["rule"], []).append((index, app))
    for x, y in itertools.permutations(list(applied), 2):
        for (i, one), (j, two) in itertools.product(applied[x], applied[y]):
            if i >= j:
                continue
            sides = [dict(letter=letter[x], touched=one["touched"], env=env_of(trace, one), parts=one["parts"]),
                     dict(letter=letter[y], touched=two["touched"], env=env_of(trace, two), parts=two["parts"])]
            found |= {(letter[x], letter[y], p) for p in relations(trace, *sides, (letter[x], letter[y]))}
    return found, len(applied)
