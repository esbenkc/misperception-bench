"""Select prompt conditions for the reviewed survey inventory without model calls."""
from collections import Counter
import csv
from pathlib import Path

INVENTORY = Path(__file__).resolve().parents[1] / 'data' / 'v4.csv'
PUBLIC = ('memory_check', 'people')
ALL = ('plain', 'official', *PUBLIC)
CORRECTNESS = {'Share correct', 'Correct first choice'}


def conditions(row):
    """Use the survey scoring metric, since even numeric items can be scored for correctness."""
    if row['human_statistic'] in CORRECTNESS:
        return PUBLIC
    if row['question_type'] == 'Second-order belief':
        return ('plain', *PUBLIC)
    return ALL


def plan(path=INVENTORY):
    with path.open(encoding='utf-8-sig', newline='') as source:
        for row in csv.DictReader(source):
            for condition in conditions(row):
                yield row, condition


if __name__ == '__main__':
    counts = Counter(condition for _, condition in plan())
    for condition in ALL:
        print(condition, counts[condition])
    print('Total per model', sum(counts.values()))
