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
        changed, deleted, inserted, parts, matches = [], [], [], None, []
        in_blocks, narrow_rhs = None, {}
        rule = self.rules.get(name)
        is_narrow = (rule is not None and rule["kind"] == "rewrite" and bool(rule["lhs"])
                     and any(rhs and len(rhs) != len(rule["lhs"]) for rhs, _, _ in rule["subs"]))
        if is_narrow:
            aligned = align_narrow(rule, tin, tout)
        else:
            aligned = None
        if aligned is not None:
            in_to_out, inserted, deleted, changed = aligned
            out = [None] * len(tout)
            for i, j in enumerate(in_to_out):
                out[j] = iin[i]
            for j in inserted:
                out[j] = self._new()
            in_blocks, narrow_rhs, ins_runs = narrow_blocks(rule, tin, tout, in_to_out, inserted, deleted, changed)
            if rule["kind"] == "rewrite" and len(rule["lhs"]) == 1:
                # E (1->2): output pairs are the match parts another step can sit between
                matches = [{out[j] for j in run} for run in ins_runs if len(run) >= 2]
            else:
                # M (2->1): input pairs are the match parts another step (e.g. D) can sit between
                matches = [{iin[i] for i in blk} for blk in in_blocks if len(blk) >= 2]
        elif rule is not None and len(tin) == len(tout):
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
            # a rule of another length only adds nodes (a deleted node stays), and so does a morphological step:
            # neither changes a sound, so no existing node is ever "changed" here
            added = inserted_positions(rule, tin, tout) if rule is not None else None
            out = [None] * len(tout)
            if added is not None:
                old = iter(iin)
                out = [None if j in added else next(old) for j in range(len(tout))]
            else:
                a, b = [base(t) for t in tin], [base(t) for t in tout]
                for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
                    out[j:j + n] = iin[i:i + n]
            for j, i in enumerate(out):
                if i is None:
                    out[j] = self._new()
                    inserted.append(j)
        tiles = []
        if is_narrow and aligned is not None:
            width = max(1, len(rule["lhs"]))
            tiles = tiling(rule, tin, tout, sorted(set(deleted) | set(changed)), width, in_to_out=in_to_out,
                           narrow_rhs=narrow_rhs)
            if width >= 2 and tiles is not None and len(ins_runs) > sum(
                    1 for b in tiles if tout[in_to_out[b[0]]].startswith("~")):
                # e.g. simultaneous M: aaaa -> ~a~a~d~a~d~ad has 3 inserted runs for 4 deleted nodes
                tiles = None
        elif changed:
            width = 2 if rule["kind"] == "metathesis" else max(1, len(rule["lhs"]))
            tiles = tiling(rule, tin, tout, changed, width)
            matches = [{iin[i] for i in block} for block in tiles or []]
        touched = {out[j] for j in inserted} | {iin[i] for i in changed} | {iin[i] for i in deleted}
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
        self.apps.append(dict(rule=name, iin=iin, tin=tin, tout=tout, changed=changed, deleted=deleted,
                              inserted=inserted, touched=touched, parts=parts, out=out, tiles=tiles,
                              matches=matches, in_blocks=in_blocks, narrow_rhs=narrow_rhs,
                              in_to_out=in_to_out if aligned is not None else None))
        self.ids, self.tok = out, list(tout)

    # ---- per application ------------------------------------------------------------------------------------
    def env_nodes(self, app, positions):
        """Ids of the live sounds the applied subrule's environment looks at, beside the given input positions."""
        rule = self.rules.get(app["rule"])
        found = set()
        if rule is None or rule["kind"] == "metathesis" or not positions:
            return found
        k = subrule_of(rule, app, positions)
        if k is None:
            return found
        _, l, r = rule["subs"][k]
        left, right = neighbours(app["tin"], min(positions), max(positions))
        if l not in (None, "#") and left is not None:
            found.add(app["iin"][left])
        if r not in (None, "#") and right is not None:
            found.add(app["iin"][right])
        return found

    def targets(self, app):
        """Input positions a rule acted on, one list per place it acted."""
        if app.get("in_blocks") is not None:
            return app["in_blocks"]
        if app["tiles"] is not None:
            return app["tiles"]
        width = max(1, len(self.rules[app["rule"]].get("lhs", [1]))) if app["rule"] in self.rules else 1
        return [app["changed"][i:i + width] for i in range(0, len(app["changed"]), width)]


def align_narrow(rule, tin, tout):
    """Exact alignment for a rewrite rule with a length-changing subrule (E 1->2, M 2->1, or mixed one-rule).
    Returns (in_to_out, inserted, deleted, changed) or None. Every tin node stays in order in tout; inserted
    nodes can only appear immediately after a newly-deleted node or another inserted node."""
    n, m = len(tin), len(tout)
    lhs = rule["lhs"]
    lhs_set = set(lhs)
    same_rhs = {c for rhs, _, _ in rule["subs"] if len(rhs) == len(lhs) for c in rhs}
    narrow_rhs = {c for rhs, _, _ in rule["subs"] if rhs and len(rhs) != len(lhs) for c in rhs}
    inf = 10 ** 9
    # dp[(i, j, can_ins)] = (cost, action) where action in ("keep", "del", "chg", "ins")
    dp = {(n, m, False): (0, None), (n, m, True): (0, None)}
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n and j == m:
                continue
            for can_ins in (False, True):
                best = (inf, None)
                if i < n and j < m:
                    ti, tj = tin[i], tout[j]
                    if ti == tj and (i + 1, j + 1, False) in dp:
                        c = dp[i + 1, j + 1, False][0]
                        if c < best[0]:
                            best = (c, "keep")
                    if alive(ti) and ti in lhs_set and tj.startswith("~") and (i + 1, j + 1, True) in dp:
                        b = base(tj)
                        if b == ti or b in same_rhs:
                            c = dp[i + 1, j + 1, True][0] + 1
                            if c < best[0]:
                                best = (c, "del")
                if can_ins and j < m and (i, j + 1, True) in dp:
                    tj = tout[j]
                    if base(tj) in narrow_rhs:
                        c = dp[i, j + 1, True][0] + 2
                        if c < best[0]:
                            best = (c, "ins")
                    elif not tj.startswith("~") and tj in same_rhs:
                        c = dp[i, j + 1, True][0] + 3
                        if c < best[0]:
                            best = (c, "ins")
                if i < n and j < m:
                    ti, tj = tin[i], tout[j]
                    if (alive(ti) and not tj.startswith("~") and tj != "+" and tj != ti
                            and ti in lhs_set and tj in same_rhs and (i + 1, j + 1, False) in dp):
                        c = dp[i + 1, j + 1, False][0] + 1
                        if c < best[0]:
                            best = (c, "chg")
                if best[1] is not None:
                    dp[i, j, can_ins] = best
    if (0, 0, False) not in dp:
        return None
    in_to_out, inserted, deleted, changed = [], [], [], []
    i, j, can_ins = 0, 0, False
    while i < n or j < m:
        _, act = dp[i, j, can_ins]
        if act == "keep":
            in_to_out.append(j)
            i, j, can_ins = i + 1, j + 1, False
        elif act == "del":
            in_to_out.append(j)
            deleted.append(i)
            i, j, can_ins = i + 1, j + 1, True
        elif act == "chg":
            in_to_out.append(j)
            changed.append(i)
            i, j, can_ins = i + 1, j + 1, False
        else:
            inserted.append(j)
            j, can_ins = j + 1, True
    return in_to_out, inserted, deleted, changed


def narrow_blocks(rule, tin, tout, in_to_out, inserted, deleted, changed):
    """Split a narrow rule's input actions into blocks, and pair each deleted block with any inserted RHS run
    immediately after it. Returns (in_blocks, narrow_rhs_by_block_start, ins_runs)."""
    width = len(rule["lhs"])
    out_to_in = {j: i for i, j in enumerate(in_to_out)}
    # contiguous runs of inserted positions in tout
    ins_runs = []
    for j in inserted:
        if ins_runs and j == ins_runs[-1][-1] + 1:
            ins_runs[-1].append(j)
        else:
            ins_runs.append([j])
    run_after = {}
    for run in ins_runs:
        prev_j = run[0] - 1
        if prev_j in out_to_in:
            run_after[out_to_in[prev_j]] = run
    # in_blocks from deleted and changed nodes
    del_set, chg_set = set(deleted), set(changed)
    live = [i for i, t in enumerate(tin) if alive(t)]
    in_blocks, narrow_rhs = [], {}

    def no_plus(a, b):
        return all(tin[x] != "+" for x in range(a + 1, b))

    k = 0
    while k < len(live):
        i = live[k]
        if i in chg_set:
            blk = live[k:k + width]
            if len(blk) == width and all(x in chg_set for x in blk) and no_plus(blk[0], blk[-1]):
                in_blocks.append(blk)
                k += width
            else:
                in_blocks.append([i])
                k += 1
        elif i in del_set:
            blk = live[k:k + width]
            if len(blk) == width and all(x in del_set for x in blk) and no_plus(blk[0], blk[-1]):
                in_blocks.append(blk)
                if blk[-1] in run_after:
                    narrow_rhs[blk[0]] = [base(tout[j]) for j in run_after[blk[-1]]]
                k += width
            else:
                # overlapping simultaneous narrow matches (e.g. M_id_M: aaa -> ~a~a~d~ad)
                in_blocks.append([i])
                if i in run_after:
                    narrow_rhs[i] = [base(tout[j]) for j in run_after[i]]
                k += 1
        else:
            k += 1
    # build overlapping lhs-matching blocks for simultaneous width-2 runs (deleted or changed)
    if width == 2:
        del_ends = {b[-1] for b in in_blocks if len(b) == 2 and all(x in del_set for x in b)}
        need_del_ov = (any(len(b) == 1 and b[0] in del_set for b in in_blocks)
                       or any(d in run_after for d in deleted if d not in del_ends))
        if need_del_ov:
            ov_blocks, ov_rhs = [], {}
            for idx, i in enumerate(deleted):
                if idx + 1 < len(deleted):
                    nxt = deleted[idx + 1]
                    if (all(tin[x].startswith("~") for x in range(i + 1, nxt))
                            and [base(tin[i]), base(tin[nxt])] == rule["lhs"]):
                        ov_blocks.append([i, nxt])
                        if nxt in run_after:
                            ov_rhs[i] = [base(tout[j]) for j in run_after[nxt]]
            if ov_blocks:
                seen_blk = {tuple(b) for b in in_blocks if len(b) == 2}
                in_blocks = ([b for b in in_blocks if not (len(b) == 1 and b[0] in del_set)]
                             + [b for b in ov_blocks if tuple(b) not in seen_blk])
                narrow_rhs.update(ov_rhs)
        ov_del = {i for i in deleted if base(tout[in_to_out[i]]) != base(tin[i])}
        if ov_del or any(len(b) == 1 and b[0] in chg_set for b in in_blocks):
            # Include deleted nodes overwritten by an overlapping C subrule (a -> ~b), and a shifted-over neighbour.
            chg_and_ov = sorted(chg_set | ov_del)
            ov_blocks = []
            for idx, i in enumerate(chg_and_ov):
                if idx + 1 < len(chg_and_ov):
                    nxt = chg_and_ov[idx + 1]
                    if (all(tin[x].startswith("~") for x in range(i + 1, nxt))
                            and [base(tin[i]), base(tin[nxt])] == rule["lhs"]):
                        ov_blocks.append([i, nxt])
            if not any(i in b for i in ov_del for b in ov_blocks) or any(
                    not any(i in b for b in ov_blocks) for i in ov_del):
                for i in ov_del:
                    if i + 1 < len(tin) and alive(tin[i + 1]) and [base(tin[i]), base(tin[i + 1])] == rule["lhs"]:
                        ov_blocks.append([i, i + 1])
            if ov_blocks:
                seen_blk = {tuple(b) for b in in_blocks if len(b) == 2}
                in_blocks = ([b for b in in_blocks if not (len(b) == 1 and b[0] in chg_set)]
                             + [b for b in ov_blocks if tuple(b) not in seen_blk])
    return sorted(in_blocks, key=lambda b: b[0]), narrow_rhs, ins_runs


def tiling(rule, tin, tout, changed, width, in_to_out=None, narrow_rhs=None):
    """The changed positions as disjoint matches of the rule (neighbouring live sounds that fit it), or None when they
    cannot be split that way: then two applications shared a sound."""
    live = [i for i, t in enumerate(tin) if alive(t) or i in changed]
    todo, out = set(changed), []
    while todo:
        first = min(todo)
        block = live[live.index(first):live.index(first) + width]
        if len(block) < width or not set(block) <= todo:
            return None
        before = [base(tin[i]) for i in block]
        if rule["kind"] == "metathesis":
            if sorted(before) != sorted(rule["pair"]) or before[::-1] != [base(tout[i]) for i in block]:
                return None
        elif rule["lhs"] and before != rule["lhs"]:
            return None
        out.append(block)
        todo -= set(block)
    return out


def subrules_share_a_sound(rule, tin):
    """Whether two matches of a simultaneous rule that took different subrules share a sound. Every match is made on the
    input, and at each start the first subrule whose environment holds takes it."""
    live = [i for i, t in enumerate(tin) if alive(t)]
    width, taken = len(rule["lhs"]), {}
    for start in range(len(live) - width + 1):
        block = live[start:start + width]
        if [tin[i] for i in block] != rule["lhs"]:
            continue
        k = next((k for k, sub in enumerate(rule["subs"]) if _holds(sub, tin, block)), None)
        if k is None:
            continue
        if any(taken.get(i, k) != k for i in block):
            return True
        taken.update(dict.fromkeys(block, k))
    return False


def inserted_positions(rule, tin, tout):
    """Where in tout the new sounds of an insertion are: of the ways to read tin inside tout, the one that puts most of
    them where the rule's environment holds, the earliest such positions on a tie. None when tout is not tin plus the
    rule's sounds. Dynamic programming over (j in tout, i in tin): tout[j] is tin[i] kept, or added before tin[i]."""
    extra = len(tout) - len(tin)
    if rule["kind"] == "metathesis" or rule["lhs"] or extra <= 0:
        return None
    sounds = {x for rhs, _, _ in rule["subs"] for x in rhs}
    best = {(len(tout), len(tin)): (0, False)}  # (j, i) -> (most environments holding from here on, add tout[j])
    for j in range(len(tout) - 1, -1, -1):
        for i in range(max(0, j - extra), min(j, len(tin)) + 1):
            here = None
            if tout[j] in sounds and (j + 1, i) in best:
                here = (best[j + 1, i][0] + insert_subrule(rule, tin, tout, j, i)[1], True)
            if i < len(tin) and tout[j] == tin[i] and (j + 1, i + 1) in best:
                if here is None or best[j + 1, i + 1][0] > here[0]:
                    here = (best[j + 1, i + 1][0], False)
            if here is not None:
                best[j, i] = here
    if (0, 0) not in best:
        return None
    added, i = set(), 0
    for j in range(len(tout)):
        if best[j, i][1]:
            added.add(j)
        else:
            i += 1
    return added


def insert_subrule(rule, tin, tout, j, before):
    """(index of the subrule that inserted tout[j] before tin[before], whether its environment holds there)."""
    fits = [k for k, (rhs, _, _) in enumerate(rule["subs"]) if tout[j] in rhs]
    for k in fits:
        if _holds_between(rule["subs"][k], tin, before, before - 1) or _holds(rule["subs"][k], tout, [j]):
            return k, True
    return (fits[0] if fits else None), False


def subrule_of(rule, app, block):
    """The subrule that acted on these input positions."""
    if app.get("in_to_out") is not None:
        j0 = app["in_to_out"][block[0]]
        deleted = app["tout"][j0].startswith("~")
        if not deleted:
            got = [base(app["tout"][app["in_to_out"][i]]) for i in block]
            fits = [k for k, sub in enumerate(rule["subs"]) if sub[0] == got]
        else:
            rhs = app["narrow_rhs"].get(block[0], [])
            fits = [k for k, sub in enumerate(rule["subs"]) if sub[0] == rhs]
        if fits:
            return next((k for k in fits if _holds(rule["subs"][k], app["tin"], block)
                         or _holds(rule["subs"][k], app["tout"], [app["in_to_out"][i] for i in block])),
                        fits[0])
        if rule["dir"] == "M" and [base(app["tin"][i]) for i in block] == rule["lhs"]:
            return next((k for k, sub in enumerate(rule["subs"]) if _holds(sub, app["tin"], block)), None)
        return None
    deleted = app["tout"][block[0]].startswith("~")
    fits = [k for k, sub in enumerate(rule["subs"]) if (not sub[0]) == deleted
            and (deleted or sub[0][0] == base(app["tout"][block[0]]))]
    return next((k for k in fits if _holds(rule["subs"][k], app["tin"], block)
                 or _holds(rule["subs"][k], app["tout"], block)), fits[0] if fits else None)


def insert_env(trace, app, only=None):
    """Ids of the sounds beside each inserted sound that its own subrule's environment looks at."""
    rule = trace.rules.get(app["rule"])
    found = set()
    if rule is None or rule["kind"] == "metathesis" or rule["lhs"]:
        return found
    for j in app["inserted"] if only is None else [only]:
        # the input position the new sound went in before
        before = j - sum(1 for x in app["inserted"] if x < j)
        k = insert_subrule(rule, app["tin"], app["tout"], j, before)[0]
        if k is None:
            continue
        _, l, r = rule["subs"][k]
        left, right = neighbours(app["tin"], before, before - 1)
        if l not in (None, "#") and left is not None:
            found.add(app["iin"][left])
        if r not in (None, "#") and right is not None:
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
        if letter in ("S", "C", "E", "M"):  # between the sounds of one match, not of two separate ones
            for match in part_step.get("matches", ()):
                own = [pos[i] for i in match if i in pos]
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
    return _holds_between(sub, tokens, min(block), max(block))


def _holds_between(sub, tokens, first, last):
    """Whether the environment holds left of `first` and right of `last`; a gap before i is (i, i - 1)."""
    _, left, right = sub
    l, r = neighbours(tokens, first, last)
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
            # two applications shared a sound only if what changed cannot be split into separate matches
            if app["tiles"] is None:
                found.add((a, a, "overlap"))
            if rule["kind"] == "metathesis":
                ends = sorted((min(x), max(x)) for x in app["tiles"] or [])
                if any(not any(alive(t) for t in app["tin"][x[1] + 1:y[0]]) for x, y in zip(ends, ends[1:])):
                    found.add((a, a, "beside"))
                continue
            ins = not rule["lhs"]
            n = max(1, len(rule["subs"][0][0])) if ins else 1  # the sounds one insertion adds
            blocks = trace.targets(app) or ([app["inserted"][i:i + n] for i in range(0, len(app["inserted"]), n)] if ins else [])
            steps = []
            for block in blocks:
                touched = {app["out"][i] for i in block} if ins else {app["iin"][i] for i in block}
                env = set().union(*(insert_env(trace, app, i) for i in block)) if ins else trace.env_nodes(app, block)
                steps.append(dict(letter=a, touched=touched, env=env, parts=None))
            for x, y in itertools.combinations(steps, 2):
                found |= {(a, a, p) for p in relations(trace, x, y, (a, a)) if p in ("same", "beside")}
        return found, applied
    if group == "one":
        applied = 0
        for app in trace.apps:
            if app["rule"] != "P1" or not app["touched"]:
                continue
            rule = trace.rules["P1"]
            per = [dict(letter=x, touched=set(), env=set(), parts=None) for x in (a, b)]
            if not rule["lhs"]:
                for j in app["inserted"]:
                    k = 0 if base(app["tout"][j]) == rule["subs"][0][0][0] else 1
                    per[k]["touched"].add(app["out"][j])
                    per[k]["env"] |= insert_env(trace, app, j)
            else:
                for block in trace.targets(app):
                    k = subrule_of(rule, app, block)
                    if k is None:
                        continue
                    ids = {app["iin"][i] for i in block}
                    per[k]["touched"] |= ids
                    per[k].setdefault("matches", []).append(ids)
                    per[k]["env"] |= trace.env_nodes(app, block)
            applied = sum(bool(p["touched"]) for p in per)
            # the positions above are split into one block per change, so a shared sound has to be read from the input
            if rule["dir"] == "M" and rule["lhs"] and subrules_share_a_sound(rule, app["tin"]):
                found.add((a, b, "overlap"))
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
            sides = [dict(letter=letter[x], touched=one["touched"], env=env_of(trace, one), parts=one["parts"],
                          matches=one["matches"]),
                     dict(letter=letter[y], touched=two["touched"], env=env_of(trace, two), parts=two["parts"],
                          matches=two["matches"])]
            found |= {(letter[x], letter[y], p) for p in relations(trace, *sides, (letter[x], letter[y]))}
    return found, len(applied)
