#!/usr/bin/env python3
"""Single-process synthetic API-flow prototype. No HTTP or authentication."""
import copy
import json

PRINCIPALS = {"fixture-a": {"tenant": "tenant-a", "role": "owner"},
              "fixture-b": {"tenant": "tenant-b", "role": "owner"},
              "fixture-reader": {"tenant": "tenant-a", "role": "reader"}}
SITE = "synthetic-bank-site-A"
ARTIFACTS = ("prompts", "responses", "documents", "ocr", "speech", "embeddings", "weights", "logs", "traces", "metrics", "telemetry", "backups", "support", "updates", "activation", "recovery", "media", "diagnostics", "registry", "keys", "failover", "admin")
NONLOCAL = {"external", "remote", "cloud", "off-site", "offsite", "domestic-cloud", "public-cloud", "vendor", "managed-cloud"}
CONNECTED = {"connected", "internet", "online", "internet-enabled", "remote", "external"}
TRACE = {"R1": "test_cross_tenant", "R2": "test_idempotent_retry", "R3": "test_stage_skip", "R4": "test_boundary_conflict", "R5": "test_airgap", "R6": "test_missing_evidence"}

def boundary(plan):
    """Known conflicts dominate incomplete evidence. Values are declarations only."""
    conflicts, missing = [], []
    if not isinstance(plan, dict):
        return {"status": "UNVERIFIED", "reasons": ["plan"]}
    # This fixture's BANK-A requirement is fixed by the course, not chosen by the caller.
    site = plan.get("required_site")
    if isinstance(site, str) and site not in ("", "unknown", "on-site", "onsite", SITE):
        conflicts.append("required_site")
    elif site != SITE:
        missing.append("required_site")
    paths = plan.get("paths")
    if not isinstance(paths, dict):
        paths = {}
        missing.append("paths")
    for name, value in paths.items():
        if isinstance(value, str) and value not in ("", "unknown", "on-site", "onsite", SITE):
            conflicts.append(str(name))
        elif value != SITE:
            missing.append(str(name))
    for name in ARTIFACTS:
        if name not in paths: missing.append(name)
    operator = plan.get("operator")
    if isinstance(operator, str) and operator not in ("", "unknown", "on-site"):
        conflicts.append("operator")
    elif operator != "on-site":
        missing.append("operator")
    operator_site = plan.get("operator_site")
    if isinstance(operator_site, str) and operator_site not in ("", "unknown", "on-site", "onsite", SITE):
        conflicts.append("operator_site")
    elif operator_site != SITE:
        missing.append("operator_site")
    attempts = plan.get("attempts")
    if not isinstance(attempts, dict):
        attempts = {}
        missing.append("attempts")
    for name, attempt in attempts.items():
        if attempt in ("blocked-external", "allowed-external"):
            conflicts.append("attempt:" + str(name))
        elif plan.get("airgap") is True and attempt in ("onsite-network", "blocked-network", "allowed-network"):
            conflicts.append("attempt:" + str(name))
        elif attempt not in ("none", "onsite-network"):
            missing.append("attempt:" + str(name))
    for name in ARTIFACTS:
        if name not in attempts: missing.append("attempt:" + name)
    if plan.get("airgap") is True:
        network = plan.get("network")
        if isinstance(network, str) and network not in ("", "unknown", "disconnected"):
            conflicts.append("network")
        elif network != "disconnected":
            missing.append("network")
        if plan.get("media_review") is False: conflicts.append("media_review")
        elif plan.get("media_review") is not True: missing.append("media_review")
        if plan.get("offline_update_review") is False: conflicts.append("offline_update_review")
        elif plan.get("offline_update_review") is not True: missing.append("offline_update_review")
    elif plan.get("airgap") is not False: missing.append("airgap")
    return {"status": "BLOCKED" if conflicts else "UNVERIFIED" if missing else "DECLARED_ONLY", "reasons": sorted(set(conflicts or missing))}

def local_plan():
    return {"required_site": SITE, "paths": dict.fromkeys(ARTIFACTS, SITE),
            "operator": "on-site", "operator_site": SITE, "attempts": dict.fromkeys(ARTIFACTS, "none"),
            "airgap": True, "network": "disconnected", "media_review": True, "offline_update_review": True}

def canonical_json(value):
    try:
        return json.dumps(value, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError):
        raise FlowError("INVALID_JSON") from None

def complete_acceptance(value):
    return isinstance(value, dict) and set(value) == set(TRACE) and all(v is True for v in value.values())

class FlowError(ValueError):
    pass

class Platform:
    def __init__(self):
        self.records, self.replays, self.events = {}, {}, []
        self.configurations = {}

    def check_current(self, tenant, record):
        # Bind subsequent checks to the exact configured declaration, not just a fresh eligible-looking plan.
        plan = record.get("plan")
        if boundary(plan)["status"] != "DECLARED_ONLY" or canonical_json(plan) != self.configurations.get(tenant):
            raise FlowError("BOUNDARY_CHANGED")
        if record.get("stage") in ("VALIDATED", "ACTIVE_FIXTURE") and not complete_acceptance(record.get("acceptance")):
            raise FlowError("UNVERIFIED_ACCEPTANCE")

    def call(self, principal, tenant, operation, payload=None, key=None):
        # A trusted test harness supplies a fixture handle. It is not a credential.
        if not isinstance(principal, str) or not isinstance(tenant, str):
            raise FlowError("DENIED_SCOPE")
        who = PRINCIPALS.get(principal)
        if who is None or who["tenant"] != tenant:
            raise FlowError("DENIED_SCOPE")
        if not isinstance(operation, str) or operation not in {"create", "configure", "validate", "activate", "read"}:
            raise FlowError("UNKNOWN_OPERATION")
        if operation == "read":
            if tenant not in self.records: raise FlowError("NOT_FOUND")
            return copy.deepcopy(self.records[tenant])
        if who["role"] != "owner": raise FlowError("DENIED_ROLE")
        if not isinstance(payload, dict) or not isinstance(key, str) or not 1 <= len(key) <= 80:
            raise FlowError("INVALID_REQUEST")
        # Reject unrecognized properties rather than accepting a supplied tenant/approval.
        allowed = {"create": {"name"}, "configure": {"plan"}, "validate": {"acceptance"}, "activate": set()}[operation]
        if set(payload) != allowed: raise FlowError("INVALID_PROPERTIES")
        canonical = canonical_json(payload)
        replay_id = (tenant, key)
        fingerprint = (operation, canonical)
        if replay_id in self.replays:
            old, result = self.replays[replay_id]
            if old != fingerprint: raise FlowError("IDEMPOTENCY_CONFLICT")
            current = self.records.get(tenant)
            if not isinstance(current, dict): raise FlowError("NOT_FOUND")
            if current.get("stage") != "REQUESTED": self.check_current(tenant, current)
            return copy.deepcopy(result)
        if operation == "create":
            if tenant in self.records: raise FlowError("ALREADY_EXISTS")
            if not isinstance(payload["name"], str) or not 1 <= len(payload["name"]) <= 40: raise FlowError("INVALID_NAME")
            record = {"stage": "REQUESTED", "name": payload["name"], "tenant": tenant}
        else:
            if tenant not in self.records: raise FlowError("NOT_FOUND")
            record = copy.deepcopy(self.records[tenant])
            required = {"configure": "REQUESTED", "validate": "CONFIGURED", "activate": "VALIDATED"}[operation]
            if record["stage"] != required: raise FlowError("INVALID_TRANSITION")
            if operation == "configure":
                decision = boundary(payload["plan"])
                if decision["status"] != "DECLARED_ONLY": raise FlowError(decision["status"] + ":" + ",".join(decision["reasons"]))
                record.update(stage="CONFIGURED", plan=copy.deepcopy(payload["plan"]))
                self.configurations[tenant] = canonical_json(payload["plan"])
            elif operation == "validate":
                # A known changed boundary takes precedence over incomplete acceptance declarations.
                self.check_current(tenant, record)
                evidence = payload["acceptance"]
                if not complete_acceptance(evidence):
                    raise FlowError("UNVERIFIED_ACCEPTANCE")
                record.update(stage="VALIDATED", acceptance=copy.deepcopy(evidence))
            else:
                self.check_current(tenant, record)
                record["stage"] = "ACTIVE_FIXTURE"
        self.records[tenant] = record
        result = {"tenant": tenant, "stage": record["stage"], "assurance": "SYNTHETIC_ONLY"}
        self.events.append({"tenant": tenant, "operation": operation, "stage": record["stage"]})
        self.replays[replay_id] = (fingerprint, copy.deepcopy(result))
        return result

def demo():
    platform = Platform()
    steps = []
    for op, data in [("create", {"name": "Synthetic bank"}), ("configure", {"plan": local_plan()}), ("validate", {"acceptance": dict.fromkeys(TRACE, True)}), ("activate", {})]:
        steps.append(platform.call("fixture-a", "tenant-a", op, data, op))
    retry = platform.call("fixture-a", "tenant-a", "activate", {}, "activate")
    bad = local_plan(); bad["paths"]["traces"] = "external"
    return {"steps": steps, "retry": retry, "event_count": len(platform.events), "external_trace": boundary(bad), "traceability": TRACE, "limitations": "In-memory trusted fixture; no HTTP, real authentication, facility assurance, actual acceptance evidence or production launch."}

if __name__ == "__main__":
    print(json.dumps(demo(), indent=2, allow_nan=False))
