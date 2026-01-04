# Process Notes - Gas Pipeline Condition Scenario Planning

## Todo List
- [x] Initialize project and git repository.
- [x] Configure environment (using system Anaconda).
- [x] Initial research on repair vs. replace costs for oil/gas pipelines.
- [x] Explore the dataset `market_pipe_thickness_loss_dataset.csv`.
- [x] Create `analysis.ipynb` and implement modelling steps:
    - [x] Cost estimation function.
    - [x] Condition classification model.
    - [x] Regression models for time-dependent variables.
    - [x] Failure event simulation.
    - [x] Scenario planning simulation (10-year horizon).
- [x] Develop web-based visualization.

## Log
- **2026-01-04**: Initialized git repo, created `process.md`. Switched from local `venv` to system Anaconda environment.
- **2026-01-04**: Performed cost research and implemented cost logic in `analysis.ipynb`.
- **2026-01-04**: Trained Condition classifier (AUROC 1.0) and degradation regression models.
- **2026-01-04**: Built 10-year simulation logic with replacement propensity.
- **2026-01-04**: Precomputed simulation results for various propensities to `sim_results.json`.
- **2026-01-04**: Created `index.html` dashboard using Plotly.js to visualize scenarios.

## Issues and Resolutions
- **Issue**: Local `venv` failed on `pyzmq`.
- **Resolution**: Switched to system Anaconda as suggested by user.
- **Issue**: `printf` for notebook creation caused JSON decoding errors.
- **Resolution**: Used a Python script with `nbformat` to reliably generate and update the notebook.
- **Issue**: Typo `bnb` in `add_scenarios.py`.
- **Resolution**: Fixed variable name to `nb`.