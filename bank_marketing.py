"""Run the Project 2 notebook from the command line."""
import argparse
import json
from pathlib import Path

from download_data import DEFAULT_DATA


NOTEBOOK = Path(__file__).with_name("FIN410_Project_2_Bank_Marketing.ipynb")


def run_notebook_cells(namespace, *, definitions_only=False):
    """Execute the same Python cells shown in the project notebook."""
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    for index, cell in enumerate(notebook["cells"], start=1):
        tags = cell["metadata"].get("tags", [])
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        compiled = compile(source, f"{NOTEBOOK.name} cell {index}", "exec")
        if "settings" in tags:
            continue
        if definitions_only and "definitions" not in tags:
            continue
        exec(compiled, namespace)


def run_experiment(source, output, mode="full"):
    import matplotlib

    if mode not in {"full", "quick"}:
        raise ValueError(f"Unknown run mode: {mode}")
    matplotlib.use("Agg")
    namespace = {
        "__file__": __file__,
        "data_path": Path(source),
        "output_path": Path(output),
        "mode": mode,
    }
    run_notebook_cells(namespace)
    return namespace["results"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--mode", choices=("quick", "full"), default="full")
    args = parser.parse_args()
    output = args.output or Path("outputs" if args.mode == "full" else "quick_outputs")
    run_experiment(args.data, output, args.mode)
    print(f"Results saved to {output}/")
