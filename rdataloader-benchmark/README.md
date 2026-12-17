# OpenFastML: RDataLoader benchmark

Fork of [JazzyJonah/OpenFastML](https://github.com/JazzyJonah/OpenFastML), which ports the original
[solarisu/OpenFastML](https://github.com/solarisu/OpenFastML) to a ROOT workflow.

The project already contains both workflows, so this `rdataloader` branch only adds this folder. To see
it:

```bash
git diff main...rdataloader
```

Part of [rdataloader-benchmarks](https://github.com/siliataider/rdataloader-benchmarks).

## What is compared

The same quantised CNN (QKeras) for electron/photon classification at the trigger, trained for 45 epochs
on calorimeter towers (3 x 3 in eta-phi, 2 layers), with the data prepared and loaded in two ways:

- **Original** (`Original/`, as in solarisu/OpenFastML): uproot and awkward preprocessing, written to
  Parquet (`Original/Data/*.parquet`), loaded into TensorFlow datasets;
- **Root** (`Root/`): RDataFrame preprocessing, written to ROOT files (`Root/Data/*.root`), loaded with
  `ROOT.Experimental.ML.RDataLoader(...).as_tensorflow()`; no conversion to Parquet.

`time_training.py` times complete trainings of both, like `Benchmarks/training_times.py` with fewer
repetitions.

## Data

The preprocessed training and validation data is part of the project (`Original/Data/`, `Root/Data/`,
under 1 MB each), so nothing has to be downloaded. To redo the preprocessing you need the raw files
described in the project's [README](../README.md).

## Run

TensorFlow 2.14, pinned by the project, needs Python 3.9 to 3.11.

```bash
git clone -b rdataloader https://github.com/siliataider/OpenFastML.git
cd OpenFastML
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r rdataloader-benchmark/requirements.txt
./rdataloader-benchmark/run.sh            # 3 trainings per workflow; ./rdataloader-benchmark/run.sh 10 for more
```

`run.sh` writes the numbers to `rdataloader-benchmark/results/latest.json`.

`rdataloader-benchmark/requirements.txt` keeps the project's pins (NumPy 1.26, TensorFlow 2.14) and only
lists what the training imports. It adds `pyarrow<21`, because newer pyarrow needs NumPy 2, and
`matplotlib`, which brings `pyparsing` that QKeras imports without declaring it.

## Results

Run on 2026-12-17 with ROOT 6.42.02 (`pip install root`), Python 3.11, TensorFlow 2.14.1, CPU only,
11th Gen Intel Core i5-11500 (12 cores, 31 GB RAM), 3 trainings of 45 epochs per workflow:

| Workflow | Mean training [s] | Relative to RDataLoader |
|---|---|---|
| Original: uproot + awkward + Parquet | 7.1 | 2.4× slower |
| Root: RDataFrame + RDataLoader | 3.0 | 1× |

Training is 2.4× faster with RDataLoader, and the conversion to Parquet is not needed. The project's own
README reports a similar ratio, 2.2×, for 100 trainings (600.5 s and 278.2 s).

`import ROOT` with the pip wheel prints a warning that the distribution is in alpha stage, and
`ERROR in cling::CIFactory::createCI(): cannot extract standard library include paths!`. TensorFlow
prints CUDA warnings on a machine without a GPU. None of them affects this benchmark.
