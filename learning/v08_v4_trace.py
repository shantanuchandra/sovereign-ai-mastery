"""V4-only trace primitives. No model loading or held-out inference entrypoint."""
from hashlib import sha256
from v08_evidence_gate import inventory_digest
from v08_tokenizer_integrity_probe import schema_complete

ARMS = ("format-constrained-v3", "format-constrained-byte-schema")


def require_ids(items):
    ids = list(items)
    if any(type(x) is not int or x < 0 for x in ids):
        raise ValueError("invalid token identity")
    return ids


class Trace:
    """Wrap a real callback without changing its allowed set or selection."""
    def __init__(self, arm, prompt_ids, delegate, token_bytes, eos_ids, designated, budget=96):
        if arm not in ARMS or type(budget) is not int or budget <= 0:
            raise ValueError("invalid arm or budget")
        self.arm, self.prompt, self.delegate = arm, require_ids(prompt_ids), delegate
        self.mapping, self.stop_ids = dict(token_bytes), set(require_ids(eos_ids))
        if (type(designated) is not int or designated not in self.stop_ids or
                self.stop_ids.intersection(self.mapping) or
                any(type(k) is not int or k < 0 or not isinstance(v, bytes) or not v
                    for k, v in self.mapping.items())):
            raise ValueError("invalid regular byte map or stop identity")
        self.designated, self.budget = designated, budget
        self.prefix, self.allowed, self.steps = [], set(), []
        self.last_attempt = None

    def callback(self, batch_id, sent):
        ids = require_ids(sent.tolist())
        n = len(self.steps)
        self.last_attempt = {"batch_id": batch_id, "observed_ids": ids}
        if (batch_id != 0 or n >= self.budget or
                ids[:len(self.prompt)] != self.prompt or len(ids) != len(self.prompt) + n):
            raise ValueError("unexpected callback sequence")
        prefix = ids[len(self.prompt):]
        if n and (prefix[:-1] != self.prefix or prefix[-1] not in self.allowed):
            raise ValueError("selected token absent from preceding allowed set")
        if any(i not in self.mapping for i in prefix):
            raise ValueError("unknown/special/stop token before final position")
        self.prefix = prefix
        raw = b"".join(self.mapping[i] for i in prefix)
        complete = schema_complete(raw)
        allowed = require_ids(self.delegate(batch_id, sent))
        actual = set(allowed)
        offered_stops = sorted(actual.intersection(self.stop_ids))
        self.steps.append({
            "prefix_ids_sha256": inventory_digest(prefix),
            "prefix_tokens": len(prefix),
            "prefix_bytes_sha256": sha256(raw).hexdigest(),
            "prefix_bytes": len(raw),
            "schema_complete": complete,
            "offered_stop_ids": offered_stops,
            "allowed_size": len(actual),
            "allowed_sha256": inventory_digest(sorted(actual)),
            # Membership is a set contract, but the historical LMFE delegate
            # may emit repeated IDs. Bind multiplicity separately without
            # changing the delegate's list, its order, or token selection.
            "allowed_list_size": len(allowed),
            "allowed_multiset_sha256": inventory_digest(sorted(allowed)),
            "duplicate_allowed_entries": len(allowed) - len(actual),
        })
        self.allowed = actual
        if not actual:
            raise ValueError("empty allowed token set")
        if self.arm == ARMS[1]:
            if len(actual) != len(allowed):
                raise ValueError("treatment duplicate allowed token entries")
            if (any(i not in self.mapping and i != self.designated for i in actual)
                    or any(i != self.designated for i in offered_stops)
                    or (offered_stops and not complete)
                    or (complete and self.designated not in actual)):
                # Retain the actual adverse offer in steps; never filter it into success.
                raise ValueError("treatment unsafe stop offer or token identity")
        self.last_attempt = None
        return allowed

    def failure_snapshot(self):
        """No inferred selection: only observed callback input and offers."""
        return {"arm": self.arm, "input_ids": list(self.prompt),
                "steps": [dict(step) for step in self.steps],
                "last_attempt": self.last_attempt}

    def finish(self, generated, raw_text):
        ids = require_ids(generated)
        if (self.last_attempt is not None or not ids or len(ids) != len(self.steps)
                or ids[:-1] != self.prefix or ids[-1] not in self.allowed):
            raise ValueError("generated token IDs do not match callbacks")
        selected_stops = [i for i in ids if i in self.stop_ids]
        if len(selected_stops) > 1 or any(i not in self.mapping for i in ids[:-1]):
            raise ValueError("stop or unknown token before final position")
        final = ids[-1]
        if final in self.stop_ids:
            body = ids[:-1]
            complete = schema_complete(b"".join(self.mapping[i] for i in body))
            mode = ("alternate_stop" if final != self.designated else
                    "complete_designated_eos" if complete else "premature_designated_eos")
        else:
            if final not in self.mapping:
                raise ValueError("unknown final token")
            body = ids
            complete = schema_complete(b"".join(self.mapping[i] for i in body))
            if len(ids) != self.budget:
                raise ValueError("unexplained short generation")
            mode = "complete_cap" if complete else "incomplete_cap"
        if self.arm == ARMS[1]:
            if mode in ("alternate_stop", "premature_designated_eos"):
                raise ValueError("unsafe treatment stop selection")
            # Compare only completed byte schemas; a partial cap can end mid UTF-8.
            if complete and (b"".join(self.mapping[i] for i in body).decode("utf-8") != raw_text
                             or not schema_complete(raw_text)):
                raise ValueError("completed byte schema disagrees with raw display")
        early = sum(not s["schema_complete"] and bool(s["offered_stop_ids"]) for s in self.steps)
        alternate = sum(any(i != self.designated for i in s["offered_stop_ids"]) for s in self.steps)
        return {"arm": self.arm, "input_ids": list(self.prompt),
                "generated_ids": ids, "steps": [dict(s) for s in self.steps],
                "stop_mode": mode, "schema_complete": complete,
                "premature_offer_callbacks": early, "alternate_offer_callbacks": alternate,
                "duplicate_offer_callbacks": sum(s["duplicate_allowed_entries"] > 0 for s in self.steps),
                "duplicate_allowed_entries": sum(s["duplicate_allowed_entries"] for s in self.steps),
                "raw_sha256": sha256(raw_text.encode("utf-8")).hexdigest()}


def verify_replay(record, fresh_trace, raw_text, tensor):
    """Recompute offers on a fresh *same-arm* adapter; no model weights needed."""
    if (record["arm"] != fresh_trace.arm or record["input_ids"] != fresh_trace.prompt):
        raise ValueError("replay arm or input identity differs")
    for n in range(len(record["generated_ids"])):
        fresh_trace.callback(0, tensor(fresh_trace.prompt + record["generated_ids"][:n]))
    actual = fresh_trace.finish(record["generated_ids"], raw_text)
    if actual != record:
        raise ValueError("replayed trace or stop facts differ")
    return actual
