"""Rebuild constitution/sw/ (the official Kiswahili text of the Constitution, Revised Edition 2005).

    python -X utf8 tools/constitution/append_sw.py [--pdf katiba.pdf] [--out constitution/sw]

Needs `pypdf` (pip) and `pdftotext` (xpdf/poppler) on the PATH. It downloads the Kiswahili PDF of Cap. 2 (2005 edition)
from the Office of the Solicitor General's e-library when --pdf is not given, checks its sha256, then runs the steps in
tools/constitution/sw/: extract (page text, margin column dropped), build (articles, structure, schedules), write (one
file per article), fixspace (word-gap repairs checked against an independent pdftotext extraction), and the three
verification scripts (shingle match, ordered word match per file, word-bag reconciliation). The README.md of the
output folder is written by hand and is not touched. Files are written with LF line endings.
"""
import argparse, hashlib, os, subprocess, sys, tempfile, urllib.request
URL = 'https://elibrary.osg.go.tz/bitstreams/820526af-351f-49c1-86fa-81fa39936189/download'
SHA = '5139799cdb5a39aaba7e222207d0dafde4d3b1367c6b54305c31d55f0eb3a241'
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sw')
def run(*a):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', *a], capture_output=True, text=True, encoding='utf-8'); print(r.stdout.strip()); r.check_returncode()
ap = argparse.ArgumentParser(); ap.add_argument('--pdf'); ap.add_argument('--out', default='constitution/sw'); a = ap.parse_args()
tmp = tempfile.mkdtemp(); pdf = a.pdf or os.path.join(tmp, 'katiba.pdf')
if not a.pdf:
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}); open(pdf, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
assert hashlib.sha256(open(pdf, 'rb').read()).hexdigest() == SHA, 'source PDF changed'
plain = os.path.join(tmp, 'plain.txt'); subprocess.run(['pdftotext', '-enc', 'UTF-8', '-f', '16', '-l', '209', pdf, plain], check=True)
pages = os.path.join(tmp, 'pages.json'); build = os.path.join(tmp, 'build'); out = os.path.join(tmp, 'out')
run(os.path.join(HERE, 'extract.py'), pdf, pages); run(os.path.join(HERE, 'build.py'), pages, build)
run(os.path.join(HERE, 'write.py'), build, out, plain); run(os.path.join(HERE, 'fixspace.py'), plain, out)
os.makedirs(a.out, exist_ok=True)
for f in os.listdir(out):
    open(os.path.join(a.out, f), 'wb').write(open(os.path.join(out, f), 'rb').read())
run(os.path.join(HERE, 'verify.py'), plain, out); run(os.path.join(HERE, 'subseq.py'), plain, out)
run(os.path.join(HERE, 'bag.py'), plain, out, pages)
