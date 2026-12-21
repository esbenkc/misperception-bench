"""Export a standalone inventory with the same full CSV download as the live page."""
import argparse
from pathlib import Path

from preview_studies import render


def export(destination):
    page = render(return_page=True)
    offline = page.split("if(location.protocol==='http:'){", 1)[0] + '</script></html>'
    destination.write_text(offline.replace('Saved snapshot', 'Offline snapshot'), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    export(parser.parse_args().destination)
