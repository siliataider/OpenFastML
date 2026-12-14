#!/usr/bin/env bash
# Run the OpenFastML RDataLoader benchmark. See README.md in this folder.
#   ./rdataloader-benchmark/run.sh       # 3 trainings per workflow
#   ./rdataloader-benchmark/run.sh 10
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE/.."
# Original/, Root/, fastml/ and egammaCNN/ are imported from the repository root
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

# Show which ROOT is used, so a wrong installation is noticed right away
python -c "import ROOT; print('ROOT', ROOT.__version__, 'from', ROOT.__file__)"

python "$HERE/time_training.py" "${1:-3}" 2>&1 | tee "$HERE/results/run.txt"
