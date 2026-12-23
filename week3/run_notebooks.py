"""Run all five notebooks in place:  pip install -r requirements.txt && python run_notebooks.py"""
import pathlib
import nbformat
from nbclient import NotebookClient
here = pathlib.Path(__file__).parent
for f in sorted(here.glob("q*.ipynb")):
    n = nbformat.read(f, 4)
    NotebookClient(n, timeout=180, resources={"metadata": {"path": str(here)}}).execute()
    nbformat.write(n, f)
    print("ran", f.name)
