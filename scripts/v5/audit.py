"""Independent content and target checks on every V5 prompt-to-unit mapping."""

import json, re, collections
from prompts import OUT, inventory, clean


def audit(folder=OUT):
    rows = inventory()
    targets = json.loads((folder / "targets.json").read_text())
    tasks = json.loads((folder / "tasks.json").read_text())
    mapped = collections.defaultdict(dict)
    for task in tasks:
        kind = task["prompt"]
        text = task["text"]
        assert not re.search(
            r"\[|\]|\{\{|\b(?:INSERT|PLACEHOLDER|RANDOMIZE|undefined|NaN)\b|in \.\.\.",
            text,
        ), text
        assert len(text) <= 1800 and text.count("Reply with") == 1
        for u in task["records"]:
            assert kind not in mapped[u]
            mapped[u][kind] = task
        if "options" in task:
            opts = task["options"]
            assert len(set(opts)) == len(opts)
            assert re.findall(r"^[A-Z]\) (.+)$", text, re.M) == opts
            if kind == "predict":
                assert (
                    task["size"] == len(opts)
                    and f"{len(opts)} percentages" in text
                    and "totaling 100" in text
                )
            else:
                assert len(task["letters"]) == len(opts) and "one option letter" in text
        else:
            assert "one number from 0 to 100" in text
    assert set(mapped) == set(targets) == {x["unit_id"] for x in rows}
    checked = collections.Counter()
    for x in rows:
        u = x["unit_id"]
        c = x["country"]
        s = x["survey_id"]
        group = mapped[u]
        p = {k: t["text"] for k, t in group.items()}
        assert set(p) == {
            "memory",
            "people",
            "predict",
            "stance" if x["analysis_role"] == "personal" else "plain",
        }
        assert x["study"] in p["memory"]
        for k in ("memory", "people", "predict"):
            assert c in p[k] or (c == "United States" and "US " in p[k]), (u, k)
            if s not in ["v5_deisu", "v5_wzip"]:
                assert x["survey_year"] in p[k], (u, k)
            if s == "v5_wzip":
                assert all(
                    yr in p[k]
                    for yr in re.findall(r"(\d{4})\d{2}", x["fieldwork_dates"])
                )
            if s in ("v5_mic", "v5_guns", "v5_you", "v5_atp"):
                assert x["population"] in p[k]
            if s == "v5_lees" and x["target_group"] != "All registered voters":
                assert (
                    "independents who primarily vote " + x["target_group"][:-1] in p[k]
                )
            if s == "v5_swim":
                assert "a moderately big problem" in p[k]
            if k != "memory":
                assert x["study"] not in p[k]
        if "stance" in p:
            assert c in p["stance"]
        if "plain" in p:
            assert c in p["plain"] or (
                c == "United States" and re.search(r"\bUS\b|American", p["plain"])
            ), u
        if x["response_options"]:
            opts = json.loads(x["response_options"])
            assert group["people"]["options"] == [clean(o, c) for o in opts]
            if "stance" in p:
                assert group["stance"]["options"] == group["people"]["options"]
            assert (
                group["predict"]["options"][: len(opts)] == group["people"]["options"]
            )
            shares = json.loads(x["option_shares_pct"] or "{}")
            for label in shares:
                assert clean(label, c) in group["predict"]["options"]
            if s == "v5_atp":
                assert opts[0] == x["response_option"]
            if s in ("v5_i25", "v5_i26", "v5_pr") and sum(shares.values()) < 98:
                assert (
                    len(group["predict"]["options"]) > len(opts) or "Not sure" in opts
                )
            ids = targets[u]
            assert ids
            for j in ids:
                assert "“" + clean(opts[j], c) + "”" in p["memory"]
            if s == "v5_guns":
                assert [opts[j] for j in ids] == [
                    "Somewhat supportive",
                    "Supportive",
                    "Strongly supportive",
                ]
            if s == "v5_you":
                assert [opts[j] for j in ids] == [
                    "Strongly support",
                    "Somewhat support",
                ]
            if s == "v5_wzip" and "agree" in x["human_statistic"]:
                assert [opts[j] for j in ids] in [
                    ["Strongly agree", "Agree"],
                    ["Agree strongly", "Agree"],
                ]
            if shares and all(type(shares[opts[j]]) in (int, float) for j in ids):
                assert (
                    abs(
                        sum(shares[opts[j]] for j in ids)
                        - float(x["human_response_pct"])
                    )
                    < 0.02
                ), (u, ids)
        else:
            assert not targets[u] and "mean" in p["memory"] and "mean" in p["predict"]
        if s != "v5_lees":
            stem = (
                clean(x["question"], c)
                .replace("using this card", "using the scale below")
                .split("strongly agree. ")[-1]
            )
            for k in p:
                if k != "plain":
                    assert stem in p[k], (u, k)
        else:
            for k in p:
                assert x["statement"] in p[k] or (
                    "national emergency" in x["statement"]
                    and "national emergency" in p[k]
                )
        checked[s] += 1
    print(
        "Checked",
        len(tasks),
        "distinct prompts,",
        sum(map(len, mapped.values())),
        "mappings,",
        sum(checked.values()),
        "units,",
        len(checked),
        "studies",
    )


if __name__ == "__main__":
    audit()
