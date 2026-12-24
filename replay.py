"""Replay the eight study notebooks in order in a clean working copy."""
from pathlib import Path
import os
import shutil
import sys

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'replay-output'
if OUT.exists():
    raise SystemExit('Move or rename replay-output before starting another run.')
for name in ['notebooks', 'tasks', 'management', 'knowledge', 'references', 'tests', 'src', 'data/approved']:
    shutil.copytree(ROOT/name, OUT/name, ignore=shutil.ignore_patterns('__pycache__', '.runtime', '.ipynb_checkpoints'))
os.environ.update(PYTHONUTF8='1', OPENBLAS_NUM_THREADS='1', MPLBACKEND='Agg')
for prefix in ['Recovered_00', '01_', '02_', '03_', '04_', '05_', '06_Mechanical', '06_extension']:
    path, = (OUT/'notebooks').glob(prefix+'*.ipynb')
    print('Running', path.name, flush=True)
    notebook = nbformat.read(path, as_version=4)
    client = NotebookClient(notebook, timeout=600, kernel_name='python3', resources={'metadata':{'path':str(path.parent)}})
    client.km = client.create_kernel_manager()
    client.km.kernel_spec.argv[0] = sys.executable
    client.owns_km = True
    client.execute()
    nbformat.write(notebook, path)
print('Finished. Open the executed copies under replay-output/notebooks/.')

