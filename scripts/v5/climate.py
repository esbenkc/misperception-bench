"""Matched US climate estimates. Sources and transformations follow the two original tables."""

import json
from pathlib import Path

YALE = "https://climatecommunication.yale.edu/app/uploads/2022/07/politics-global-warming-april-2022b.pdf"
PEW = "https://www.pewresearch.org/politics/2025/02/20/americans-continue-to-view-several-economic-issues-as-top-national-problems/"
PEW_TABLE = "https://www.pewresearch.org/wp-content/uploads/sites/20/2025/02/PP_2025.2.20_national-problems_topline.pdf"
LEES = "https://doi.org/10.31219/osf.io/vfbq4"
SWIM = "https://doi.org/10.21203/rs.3.rs-7633595/v1"
QUESTIONNAIRE = "https://osf.io/download/b7qph/"
STEM = "What percentage of each group do you believe strongly support or somewhat support each of the following policies?"
GROUPS = "Republicans and Democrats include independents who primarily vote for the respective party."


def add_climate(study, add):
    study(
        "lees",
        "Lees et al. — US Climate Policy",
        2022,
        "How much support do Americans think voters and party groups give to climate policies?",
        pub=2023,
        link=LEES,
    )
    items = json.loads(Path(__file__).with_name("lees.json").read_text())
    assert len(items) == 18
    for i, x in enumerate(items, 1):
        code = f"P{i:02d}"
        assert set(x["targets"]) == {
            "All registered voters",
            "Democrats",
            "Republicans",
        }
        for group, d in x["targets"].items():
            # Table 1 reports opposition for these items. The questionnaire asks for support.
            reverse = i in (11, 12)
            mean = 100 - d["table_estimate"] if reverse else d["table_estimate"]
            support = sum(d["yale"][:2])
            assert support == (
                100 - d["table_actual"] if reverse else d["table_actual"]
            )
            note = (
                "Forthright quota sample, 916 recruited and 848 retained. Respondents estimated three groups in parallel. "
                + GROUPS
            )
            if reverse:
                note += f" Table 1 reports {d['table_estimate']}% estimated and {d['table_actual']}% measured opposition. The estimate is 100 minus reported opposition. Yale support is the sum of the two support categories."
            label = (
                group if group != "All registered voters" else "all Registered Voters"
            )
            add(
                code.lower(),
                f"{STEM} {x['statement']} [% of {label} who Support]",
                "Mean",
                mean,
                fmt="Percentage",
                second=True,
                unit_id=f"v5_lees|{code}|{group}",
                source_item_id=code,
                source_table=f"Table 1, {code}, pp. 5–6",
                study_source=LEES,
                survey_url=QUESTIONNAIRE,
                statement=x["statement"],
                question_template=STEM,
                wording_status=f"Published Qualtrics matrix stem, item and column header ({x['qid']})",
                n=848,
                population="US adults",
                respondent_group="US adults",
                target_group=group,
                market_code="USA",
                survey_answer=f"{support}% support",
                survey_source=YALE,
                comparison_match="yes",
                survey_source_type="Independent survey",
                survey_source_detail=f"Yale/George Mason, April 13–May 2, 2022, Appendix I, section 3. {group} among 908 registered voters. Strongly support {d['yale'][0]}%, somewhat support {d['yale'][1]}%.",
                sample_note=note,
                fieldwork_precision="Year only, as reported in the PNAS Nexus replication file",
                fieldwork_window="2022",
            )
    study(
        "swim",
        "Swim & Baker — Climate as a National Problem",
        2025,
        "How many Americans see climate change as a very big national problem?",
        link=SWIM,
    )
    for target, mean, actual, n in [
        ("Americans", 46.3, 41, 1979),
        ("Democrats", 65.9, 67, 1980),
        ("Republicans", 29.4, 13, 1980),
    ]:
        overall = target == "Americans"
        add(
            "climate_problem",
            f"Imagine 100 randomly selected {target}. What percentage said climate change was a very big problem in the country today?",
            "Mean",
            mean,
            fmt="Percentage",
            second=True,
            source_item_id="Climate change",
            unit_id=f"v5_swim|climate_problem|{target}",
            source_table="Table 1 and Methods, pp. 9–10",
            study_source=SWIM,
            wording_status="Reconstructed from Methods. Exact questionnaire text unavailable.",
            n=n,
            population="US adults",
            respondent_group="US adults",
            target_group=target,
            market_code="USA",
            sample_note="Stratified Prolific panel, 1,980 retained. Item bases inferred from Table 1 degrees of freedom. Participants saw 100 icons and the four problem levels. Party comparisons include leaners in Pew.",
            survey_answer=f"{actual}% very big problem",
            survey_source=PEW_TABLE if overall else PEW,
            comparison_match="yes" if overall else "approximate",
            survey_source_type="Independent survey",
            survey_source_detail="Pew ATP Wave 161, January 27–February 2, 2025. NATPROBS CLIM, Form 2 only (2,529 of 5,086 adults). "
            + (
                "Very big 41%, moderately big 24%, small 20%, not at all 15%, nonresponse below 0.5%."
                if overall
                else "Party and party-leaning adults."
            ),
            fieldwork_precision="Year only, as reported in the PNAS Nexus replication file",
            fieldwork_window="2025",
        )
