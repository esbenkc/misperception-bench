"""Prepare the approved V4.1 rerun without overwriting historical responses."""

from collections import Counter
import json

if __package__:
    from .build_v41 import DATA, OUT, read, mic_edits, ageing_edits
    from .survey_bands_v41 import batch
else:
    from build_v41 import DATA, OUT, read, mic_edits, ageing_edits
    from survey_bands_v41 import batch

FOLDER = OUT / "approved"


def prepare():
    tasks = []
    for p, r in zip(read(OUT / "prompts.csv"), read(DATA / "v4.1.csv"), strict=True):
        assert p["question_id"] == r["question_id"] and p["country"] == r["country"]
        edits = mic_edits(p, r)[1] if p["survey_id"] == "moreincommon" else ageing_edits(p)
        for k, text in edits.items():
            assert text != p[k]
            tasks.append(dict(records=[p["record"]], prompt=k, text=text))
    tasks.extend(batch()[0])
    assert Counter(t["prompt"] for t in tasks) == dict(
        plain=115, official=64, memory=51, people=80, predict=29
    )
    assert len(set((t["records"][0].split(":")[0], t["prompt"]) for t in tasks)) == 339
    return tasks


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    path = FOLDER / "tasks.json"
    raw = json.dumps(prepare(), indent=1, ensure_ascii=False) + "\n"
    if any(FOLDER.glob("*.jsonl")) and raw != path.read_text():
        raise ValueError("Cannot change prompts of active run")
    path.write_text(raw)
    (FOLDER / "band_targets.json").write_text(
        json.dumps(batch()[1], ensure_ascii=False, indent=1) + "\n"
    )
