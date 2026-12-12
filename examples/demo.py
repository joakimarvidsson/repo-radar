"""Run a local demo, or benchmark fresh CLI processes on a synthetic tree (Unix)."""

import json
import os
import resource
import shutil
import subprocess
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter


def run(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["repo-radar", *args, "--config", "demo.yaml"],
        cwd=root,
        env={**os.environ, "REPO_RADAR_STATE_PATH": str(root / "state.json")},
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    return result.stdout.split("summary:\n", 1)[-1]


def demo(root: Path) -> None:
    shutil.copytree(Path(__file__).with_name("workspace"), root / "workspace")
    print(run(root, "scan", "--dry-run"))
    run(root, "handoff")
    print((root / "outputs/agent_handoff.md").read_text().replace(str(root), "/demo"))


def benchmark(root: Path) -> None:
    for index in range(100):
        project = root / "workspace" / f"project-{index}"
        project.mkdir(parents=True)
        (project / "package.json").write_text(json.dumps({"name": project.name}))
        (project / f"{index}.js").write_text(f"export default {index};\n")
    durations = []
    for _ in range(5):
        start = perf_counter()
        result = run(root, "scan", "--dry-run")
        durations.append(perf_counter() - start)
        if "total discovered: 100\n" not in result:
            raise RuntimeError(result)
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    mib = rss / (1024**2 if sys.platform == "darwin" else 1024)
    print(f"100 projects, 5 scans: median {median(durations):.3f}s, peak child RSS {mib:.1f} MiB")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        shutil.copy(Path(__file__).with_name("demo.yaml"), root)
        if sys.argv[1:] == ["--benchmark"]:
            benchmark(root)
        else:
            demo(root)
