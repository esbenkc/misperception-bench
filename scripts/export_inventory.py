"""Export a standalone survey inventory with embedded study and data downloads."""
import argparse
import base64
import io
import json
from pathlib import Path
import zipfile

from preview_studies import DATA, HTML, render


def export(destination):
    snapshot = render()
    files = {'studies.csv': (DATA / 'studies.csv').read_bytes()}
    for study in snapshot['rows']:
        name = study['references_file']
        files[name] = (DATA / name).read_bytes()
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as out:
        for name, data in files.items():
            out.writestr(name, data)
    files['Survey inventory.zip'] = archive.getvalue()
    encoded = {name: base64.b64encode(data).decode() for name, data in files.items()}
    html = HTML.read_text().split("if(location.protocol==='http:'){", 1)[0] + '</script></html>'
    html = html.replace('Saved snapshot', 'Offline snapshot').replace(
        '<a href="studies.csv" download>Download CSV ↓</a>',
        '<a id="summaryCsv">Study summary CSV ↓</a><a id="allCsv">Download all CSVs (.zip) ↓</a>')
    html = html.replace('let csvURL;', 'const embedded = ' + json.dumps(encoded) + """;
const downloads=new Map();
function offlineFile(link,name){
 if(!downloads.has(name)){
  const bytes=Uint8Array.from(atob(embedded[name]),c=>c.charCodeAt(0));
  downloads.set(name,URL.createObjectURL(new Blob([bytes],{type:name.endsWith('.zip')?'application/zip':'text/csv;charset=utf-8'})));
 }
 link.href=downloads.get(name);
 link.download=name.split('/').pop();
}
offlineFile(el('summaryCsv'),'studies.csv');
offlineFile(el('allCsv'),'Survey inventory.zip');
let csvURL;""").replace("el('download').href=study.references_file;el('download').download='';",
                       "offlineFile(el('download'),study.references_file);").replace(
        "link.href=r.references_file;link.download='';", "offlineFile(link,r.references_file);")
    if 'fetch(' in html or 'href="studies.csv"' in html or 'href=study.references_file' in html or 'href=r.references_file' in html:
        raise ValueError('Offline export still depends on local files or the live server')
    destination.write_text(html)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    export(parser.parse_args().destination)
