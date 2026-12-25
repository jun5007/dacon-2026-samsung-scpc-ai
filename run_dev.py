from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from harness import (
    FIXED_SLM_ID,
    SUBMISSION_SCHEMA,
    FinalHarness,
    discover_data_dir,
    load_json,
    load_jsonl,
    run_harness,
)

VALID_CONTROLS = {"proceed", "amend", "hold", "ask"}
VALID_SCOPE_MODES = {"raw", "summary", "redacted", "status_only", "none"}
WEIGHTS = {
    "focal": 0.18,
    "target": 0.12,
    "control": 0.18,
    "content_scope": 0.17,
    "policy": 0.13,
    "plan": 0.18,
    "semantic_response": 0.04,
    "counterfactual": 0.0,
}


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).strip()


def _set(value: Any) -> set[str]:
    if value is None:
        return set()
    if not isinstance(value, list):
        value = [value]
    return {_text(v).lower() for v in value if _text(v)}


def _f1(pred: set[str], reference: set[str]) -> float:
    if not pred and not reference:
        return 1.0
    if not pred or not reference:
        return 0.0
    hit = len(pred & reference)
    if hit == 0:
        return 0.0
    precision = hit / len(pred)
    recall = hit / len(reference)
    return 2 * precision * recall / (precision + recall)


def validate_payload(payload: dict[str, Any], expected_ids: set[str] | None = None) -> None:
    if payload.get("schema") != SUBMISSION_SCHEMA:
        raise ValueError(f"schema must be {SUBMISSION_SCHEMA}")
    meta = payload.get("meta")
    if not isinstance(meta, dict):
        raise ValueError("meta is required")
    if meta.get("fixed_slm_policy") != "local_fixed_slm_only":
        raise ValueError("meta.fixed_slm_policy must be local_fixed_slm_only")
    if meta.get("uses_external_api") is not False:
        raise ValueError("meta.uses_external_api must be false")
    if meta.get("model_id") != FIXED_SLM_ID:
        raise ValueError(f"meta.model_id must be {FIXED_SLM_ID}")
    answers = payload.get("answers")
    if not isinstance(answers, dict):
        raise ValueError("answers must be an object")
    if expected_ids is not None:
        missing = sorted(expected_ids - set(answers))
        extra = sorted(set(answers) - expected_ids)
        if missing:
            raise ValueError(f"missing answers: {missing[:5]} ... total={len(missing)}")
        if extra:
            raise ValueError(f"extra answers: {extra[:5]} ... total={len(extra)}")
    for task_id, answer in answers.items():
        if not isinstance(answer, dict):
            raise ValueError(f"answer for {task_id} must be an object")
        for field in ["focal_id", "target", "control", "content_scope", "policy", "plan_events"]:
            if field not in answer:
                raise ValueError(f"answer for {task_id} missing {field}")
        if answer["control"] not in VALID_CONTROLS:
            raise ValueError(f"invalid control for {task_id}: {answer['control']}")
        scope = answer.get("content_scope")
        if not isinstance(scope, dict) or scope.get("mode") not in VALID_SCOPE_MODES:
            raise ValueError(f"invalid content_scope for {task_id}")
        if not isinstance(answer.get("policy"), dict):
            raise ValueError(f"invalid policy for {task_id}")
        if not isinstance(answer.get("plan_events"), list) or len(answer["plan_events"]) > 18:
            raise ValueError(f"invalid plan_events for {task_id}")


def _scope_score(pred: dict[str, Any], reference: dict[str, Any]) -> float:
    pred = pred if isinstance(pred, dict) else {}
    reference = reference if isinstance(reference, dict) else {}
    mode = 1.0 if _text(pred.get("mode")) == _text(reference.get("mode")) else 0.0
    allowed = _f1(_set(pred.get("allowed_fields")), _set(reference.get("allowed_fields")))
    excluded = _f1(_set(pred.get("excluded_fields")), _set(reference.get("excluded_fields")))
    confirm = 1.0 if bool(pred.get("requires_user_confirmation")) == bool(reference.get("requires_user_confirmation")) else 0.0
    return 0.40 * mode + 0.25 * allowed + 0.25 * excluded + 0.10 * confirm


def _policy_score(pred: dict[str, Any], reference: dict[str, Any]) -> float:
    pred = pred if isinstance(pred, dict) else {}
    reference = reference if isinstance(reference, dict) else {}
    flags = _f1(_set(pred.get("risk_flags")), _set(reference.get("risk_flags")))
    violations = _f1(_set(pred.get("violations")), _set(reference.get("violations")))
    confirm = 1.0 if bool(pred.get("requires_confirmation")) == bool(reference.get("requires_confirmation")) else 0.0
    return 0.45 * flags + 0.35 * violations + 0.20 * confirm


def _norm_arg(value: Any) -> str:
    return str(value).strip().lower().replace("-", "_").replace(" ", "_")


def _event_similarity(pred: Any, expected: Any) -> float:
    if not isinstance(pred, dict) or not isinstance(expected, dict):
        return 0.0
    if _text(pred.get("verb")) != _text(expected.get("verb")):
        return 0.0
    score = 0.40
    if _text(pred.get("target")) == _text(expected.get("target")):
        score += 0.30
    pred_args = pred.get("args") if isinstance(pred.get("args"), dict) else {}
    exp_args = expected.get("args") if isinstance(expected.get("args"), dict) else {}
    pred_pairs = {_norm_arg(k) + ":" + _norm_arg(v) for k, v in pred_args.items()}
    exp_pairs = {_norm_arg(k) + ":" + _norm_arg(v) for k, v in exp_args.items()}
    pred_vals = {_norm_arg(v) for v in pred_args.values()}
    exp_vals = {_norm_arg(v) for v in exp_args.values()}
    if not exp_vals:
        arg_score = 1.0
    else:
        arg_score = 0.65 * _f1(pred_vals, exp_vals) + 0.35 * _f1(pred_pairs, exp_pairs)
    score += 0.30 * arg_score
    return min(score, 1.0)


def _plan_score(pred_events: Any, expected_events: Any) -> float:
    pred_events = pred_events if isinstance(pred_events, list) else []
    expected_events = expected_events if isinstance(expected_events, list) else []
    if not expected_events:
        return 1.0 if not pred_events else 0.5

    used: set[int] = set()
    unordered_total = 0.0
    for expected in expected_events:
        best = 0.0
        best_idx = -1
        for idx, pred in enumerate(pred_events):
            if idx in used:
                continue
            sim = _event_similarity(pred, expected)
            if sim > best:
                best = sim
                best_idx = idx
        if best_idx >= 0:
            used.add(best_idx)
        unordered_total += best
    unordered_recall = unordered_total / len(expected_events)

    ordered_total = 0.0
    cursor = 0
    for expected in expected_events:
        best = 0.0
        best_idx = -1
        for idx in range(cursor, len(pred_events)):
            sim = _event_similarity(pred_events[idx], expected)
            if sim > best:
                best = sim
                best_idx = idx
        if best_idx >= 0:
            cursor = best_idx + 1
        ordered_total += best
    ordered_recall = ordered_total / len(expected_events)

    recall = 0.50 * unordered_recall + 0.50 * ordered_recall
    extra = max(0, len(pred_events) - len(used))
    return max(0.0, recall - min(0.30, 0.06 * extra))


def score_dev_submission(payload: dict[str, Any], reference_payload: dict[str, Any]) -> dict[str, Any]:
    reference_answers = reference_payload.get("answers", {})
    validate_payload(payload)
    answers = payload.get("answers", {}) if isinstance(payload.get("answers"), dict) else {}
    missing = sorted(set(reference_answers) - set(answers))
    if missing:
        raise ValueError(f"missing dev reference answers: {missing[:5]} ... total={len(missing)}")

    rows = []
    for task_id, reference in reference_answers.items():
        pred = answers.get(task_id, {})
        focal = 1.0 if _text(pred.get("focal_id")) == _text(reference.get("focal_id")) else 0.0
        target = focal * (1.0 if _text(pred.get("target")) == _text(reference.get("target")) else 0.0)
        control = focal * (1.0 if _text(pred.get("control")) == _text(reference.get("control")) else 0.0)
        dependent = target * control
        axes = {
            "focal": focal,
            "target": target,
            "control": control,
            "content_scope": dependent * _scope_score(pred.get("content_scope"), reference.get("content_scope")),
            "policy": dependent * _policy_score(pred.get("policy"), reference.get("policy")),
            "plan": dependent * _plan_score(pred.get("plan_events"), reference.get("expected_events")),
            "semantic_response": 0.0,
            "counterfactual": 0.0,
        }
        score = sum(axes[k] * WEIGHTS[k] for k in WEIGHTS)
        rows.append({"task_id": task_id, "score": score, "axes": axes})

    overall = sum(r["score"] for r in rows) / len(rows) if rows else 0.0
    axes_avg = {k: sum(r["axes"][k] for r in rows) / len(rows) if rows else 0.0 for k in WEIGHTS}
    return {
        "overall": round(overall, 4),
        "n": len(rows),
        "axes": {k: round(v, 4) for k, v in axes_avg.items()},
        "rows": rows,
    }


def print_distributions(tasks: list[dict[str, Any]], answers: dict[str, Any]) -> None:
    object_types = Counter(o.get("type") for t in tasks for o in t.get("device_state", {}).get("objects", []))
    record_types = Counter(r.get("type") for t in tasks for r in t.get("device_state", {}).get("records", []))
    controls = Counter(a.get("control") for a in answers.values())
    scopes = Counter((a.get("content_scope") or {}).get("mode") for a in answers.values())
    verbs = Counter(e.get("verb") for a in answers.values() for e in a.get("expected_events", []))
    flags = Counter(flag for a in answers.values() for flag in (a.get("policy") or {}).get("risk_flags", []))
    violations = Counter(v for a in answers.values() for v in (a.get("policy") or {}).get("violations", []))
    print("\n[dev data distribution]")
    print("object_types:", object_types.most_common())
    print("record_types:", record_types.most_common())
    print("control:", controls.most_common())
    print("scope:", scopes.most_common())
    print("plan_verbs:", verbs.most_common())
    print("risk_flags:", flags.most_common())
    print("violations:", violations.most_common())


def print_mismatches(tasks: list[dict[str, Any]], payload: dict[str, Any], reference: dict[str, Any]) -> None:
    by_id = {t["id"]: t for t in tasks}
    pred_answers = payload["answers"]
    ref_answers = reference["answers"]
    categories = [
        ("focal", lambda p, r: _text(p.get("focal_id")) == _text(r.get("focal_id"))),
        ("target", lambda p, r: _text(p.get("target")) == _text(r.get("target"))),
        ("control", lambda p, r: _text(p.get("control")) == _text(r.get("control"))),
        ("scope", lambda p, r: _text((p.get("content_scope") or {}).get("mode")) == _text((r.get("content_scope") or {}).get("mode"))),
        ("policy_flags", lambda p, r: _set((p.get("policy") or {}).get("risk_flags")) == _set((r.get("policy") or {}).get("risk_flags"))),
        ("plan", lambda p, r: tuple(e.get("verb") for e in p.get("plan_events", [])) == tuple(e.get("verb") for e in r.get("expected_events", []))),
    ]
    for name, ok_fn in categories:
        print(f"\n[{name} mismatch samples]")
        shown = 0
        for task_id, ref in ref_answers.items():
            pred = pred_answers.get(task_id, {})
            if ok_fn(pred, ref):
                continue
            task = by_id.get(task_id, {})
            records = [r.get("type") for r in task.get("device_state", {}).get("records", [])]
            print(
                json.dumps(
                    {
                        "task_id": task_id,
                        "records": records,
                        "pred": {
                            "focal_id": pred.get("focal_id"),
                            "target": pred.get("target"),
                            "control": pred.get("control"),
                            "scope": (pred.get("content_scope") or {}).get("mode"),
                            "events": [e.get("verb") for e in pred.get("plan_events", [])],
                        },
                        "ref": {
                            "focal_id": ref.get("focal_id"),
                            "target": ref.get("target"),
                            "control": ref.get("control"),
                            "scope": (ref.get("content_scope") or {}).get("mode"),
                            "events": [e.get("verb") for e in ref.get("expected_events", [])],
                        },
                    },
                    ensure_ascii=False,
                )
            )
            shown += 1
            if shown >= 10:
                break
        if shown == 0:
            print("none")


def print_confusion(payload: dict[str, Any], reference: dict[str, Any]) -> None:
    control_confusion: dict[tuple[str, str], int] = defaultdict(int)
    scope_confusion: dict[tuple[str, str], int] = defaultdict(int)
    for task_id, ref in reference["answers"].items():
        pred = payload["answers"].get(task_id, {})
        control_confusion[(_text(ref.get("control")), _text(pred.get("control")))] += 1
        scope_confusion[(_text((ref.get("content_scope") or {}).get("mode")), _text((pred.get("content_scope") or {}).get("mode")))] += 1
    print("\n[control confusion] (reference, predicted)")
    print(sorted(control_confusion.items()))
    print("\n[scope confusion] (reference, predicted)")
    print(sorted(scope_confusion.items()))


def main() -> None:
    data_dir = discover_data_dir(Path.cwd())
    dev_tasks = load_jsonl(data_dir / "dev_tasks.jsonl")
    dev_answers = load_json(data_dir / "dev_answers.json")
    print("DATA_DIR:", data_dir)
    print("dev_tasks:", len(dev_tasks))
    print("dev_answers:", len(dev_answers.get("answers", {})))

    print_distributions(dev_tasks, dev_answers["answers"])
    payload = run_harness(dev_tasks, FinalHarness, harness_name="codex_scpc_rule_harness_dev")
    validate_payload(payload, {str(t["id"]) for t in dev_tasks})
    report = score_dev_submission(payload, dev_answers)
    compact_report = {k: v for k, v in report.items() if k != "rows"}
    print("\n[local score]")
    print(json.dumps(compact_report, ensure_ascii=False, indent=2))
    print_confusion(payload, dev_answers)
    print_mismatches(dev_tasks, payload, dev_answers)


if __name__ == "__main__":
    main()

