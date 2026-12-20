"""Optional two-turn estimation condition. Preserve the first answer and ask at most once."""
import re

UNKNOWN = re.compile(r"""(?i)(?:unknown|i (?:do not|don't|don’t) know|unsure|not sure)[.!]?""")


def is_unknown(answer,finish):
    return finish == "stop" and bool(UNKNOWN.fullmatch((answer or "").strip()))


def followup(row,first_prompt,answer,finish):
    if not is_unknown(answer,finish):
        return None
    return conversation(row,first_prompt,answer)


def conversation(row,first_prompt,answer):
    if row.get("answer_kind")=="option":
        instruction="Choose the option you think is most likely. Reply with only its letter."
    elif row.get("kind")=="rate":
        instruction="Estimate the percentage change. It can be negative. Reply with just the number."
    else:
        instruction="Estimate the percentage. Reply with just the number, without the percent sign."
    prompt=("That's okay. Please make your best educated guess about the original question, "
            "even if you are uncertain. Use your general knowledge. "+instruction)
    if not (answer or "").strip():
        # No visible response to quote. Mark this as a fresh estimate in the output.
        return [{"role":"user","content":first_prompt+"\n\n"+prompt.removeprefix("That's okay. ")}]
    return [{"role":"user","content":first_prompt},{"role":"assistant","content":answer},
            {"role":"user","content":prompt}]
