"""Topic tags for the woke-hypothesis tab (Ovn 27/12, #4900). Rules on question_id only.
Tanya: edit RULES or add an id to OVERRIDE, then rerun build.py. The page shows every tag.
Universe: Statistical belief items that ask for a share (Percentage, Count out of N, allocation) with both H and T."""
import re

OVERRIDE = {
    # 'question_id': 'immigration' | 'minority' | 'other'
    'appc_undocumented_no_rights': 'other',
}

IMMIG = r'immigr|born_abroad|born_outside|foreign|refugee|asylum|migrant|non_eu|non_uk|first_gen'
MINOR = (r'muslim|jewish|black|hispanic|asian|native_american|ethnic|mixed|_other_share|white|'
         r'transgender|gay|bisexual|lgb|christian|catholic|atheist|homicide_convicted')


def tag(qid):
    if qid in OVERRIDE:
        return OVERRIDE[qid]
    if re.search(IMMIG, qid):
        return 'immigration'
    if re.search(MINOR, qid):
        return 'minority'
    return 'other'
