"""Run a specified notebook from a new local kernel and save only on success."""
import os
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[2]
for key in ["JUPYTER_DATA_DIR", "JUPYTER_CONFIG_DIR", "JUPYTER_RUNTIME_DIR",
            "IPYTHONDIR", "MPLCONFIGDIR"]:
    directory = base / ".cache" / key
    directory.mkdir(parents=True, exist_ok=True)
    os.environ[key] = str(directory)
os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]

import nbformat
from nbclient import NotebookClient

if __name__ == "__main__":
    for file in sorted((base / "python").glob(sys.argv[1] + "*.ipynb")):
        notebook = nbformat.read(file, as_version=4)
        NotebookClient(notebook, timeout=180, kernel_name="python3").execute(cwd=str(base/"python"))
        nbformat.validate(notebook)
        nbformat.write(notebook, file.with_suffix(".tmp.ipynb"))
        file.with_suffix(".tmp.ipynb").replace(file)
        print(file.name, "executed")
