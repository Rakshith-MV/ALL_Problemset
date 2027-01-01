"""Grading single responses and scoring a mock with a paper's scoring_rules.

scoring_rules JSON:
    {"verified": bool, "note": str,
     "by_section": {"A": {"correct": 3, "wrong": -1, "blank": 0, "limit": 15}, ...},
     "by_type":    {"MCQ": {...}, "TF": {...}}}
A problem's rule is looked up by its source section, then by its type, then
falls back to the problem's own marks/negative_marks, then to +1/0/0.

"limit" is an "attempt any N" rule (CSIR-UGC NET): only the first N answered questions of the
section are marked, the rest are not counted, and the section's maximum is N questions' worth.
"""


from . import shortanswer


def is_blank(response):
    return response is None or response == [] or response == ""


def grade(problem, response):
    """True/False for an answered problem, None when blank or malformed."""
    if is_blank(response):
        return None
    answer = problem["answer"]
    if problem["type"] == "SA":
        return shortanswer.grade(problem, response)
    if problem["type"] == "NAT":
        try:
            value = float(response[0] if isinstance(response, list) else response)
        except (TypeError, ValueError):
            return None
        tol = problem.get("tolerance") or 0.0
        return abs(value - float(answer[0])) <= tol + 1e-12
    if not isinstance(response, list) or not all(isinstance(i, int) for i in response):
        return None
    if problem["type"] in ("MCQ", "TF") and len(response) != 1:
        return None
    return sorted(set(response)) == sorted(answer)


def rule_for(problem, rules):
    rules = rules or {}
    section = (problem.get("source") or {}).get("section")
    rule = (rules.get("by_section") or {}).get(section) if section else None
    rule = rule or (rules.get("by_type") or {}).get(problem["type"])
    if rule:
        return {"correct": rule.get("correct", 1), "wrong": rule.get("wrong", 0),
                "blank": rule.get("blank", 0), "limit": rule.get("limit")}
    return {
        "correct": problem.get("marks") if problem.get("marks") is not None else 1,
        "wrong": -(problem.get("negative_marks") or 0),
        "blank": 0,
        "limit": None,
    }


def score_mock(problems, sections, responses, times, rules):
    """Score a submitted mock.

    problems:  {problem_id: problem dict}
    sections:  [{id, name, problem_ids}]
    responses: {problem_id: response}; times: {problem_id: seconds}
    Returns totals, per-section and per-topic breakdowns, and per-question rows.
    """
    total = {"score": 0.0, "max": 0.0, "correct": 0, "wrong": 0, "blank": 0, "time_sec": 0.0}
    by_section, by_topic, questions = [], {}, []

    for sec in sections:
        s = {"id": sec["id"], "name": sec["name"], "score": 0.0, "max": 0.0,
             "correct": 0, "wrong": 0, "blank": 0}
        limit = rule_for({"type": "", "source": {"section": sec["id"]}}, rules).get("limit")
        answered = 0
        for pid in sec["problem_ids"]:
            p = problems[pid]
            rule = rule_for({**p, "source": {**(p.get("source") or {}), "section": sec["id"]}}, rules)
            resp = responses.get(pid)
            verdict = grade(p, resp)
            outcome = "blank" if verdict is None else ("correct" if verdict else "wrong")
            extra = False
            if verdict is not None:
                answered += 1
                extra = bool(limit) and answered > limit
                if extra:
                    outcome = "blank"
            marks = 0 if extra else rule[outcome]
            t = float(times.get(pid) or 0)

            for bucket in (s, total):
                bucket["score"] += marks
                bucket["max"] += 0 if limit else rule["correct"]
                bucket[outcome] += 1
            if extra:
                s["extra"] = s.get("extra", 0) + 1
            total["time_sec"] += t

            for tid in p.get("topic_ids") or ["untagged"]:
                tb = by_topic.setdefault(tid, {"topic_id": tid, "attempted": 0, "correct": 0,
                                               "total": 0, "score": 0.0, "max": 0.0, "time_sec": 0.0})
                tb["total"] += 1
                tb["attempted"] += outcome != "blank"
                tb["correct"] += outcome == "correct"
                tb["score"] += marks
                tb["max"] += rule["correct"]
                tb["time_sec"] += t

            questions.append({"problem_id": pid, "section": sec["id"], "response": resp,
                              "answer": p["answer"], "outcome": outcome, "marks": marks,
                              "time_sec": t, **({"extra": True} if extra else {})})
        if limit:
            full = min(limit, len(sec["problem_ids"])) * rule_for({"type": "", "source": {"section": sec["id"]}}, rules)["correct"]
            s["max"] = full
            s["limit"] = limit
            total["max"] += full
        by_section.append(s)

    for tb in by_topic.values():
        tb["accuracy"] = tb["correct"] / tb["attempted"] if tb["attempted"] else None

    return {
        "total": total,
        "by_section": by_section,
        "by_topic": sorted(by_topic.values(), key=lambda t: t["topic_id"]),
        "questions": questions,
        "rules_verified": bool((rules or {}).get("verified")),
        "rules_note": (rules or {}).get("note"),
    }
