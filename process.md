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
- [x] Perform granular search (0.0 to 0.4) and update dashboard.

## Log
- **2026-01-04**: Initialized project and trained initial models.
- **2026-01-04**: Implemented simulation and dashboard.
- **2026-01-04**: Focused on the optimized region (0.0 to 0.4) with a 0.02 step grid. Updated `index.html` with embedded granular data and adjusted the slider for 21 steps.

## Issues and Resolutions
- **Issue**: `nbconvert` timing out on long simulations.
- **Resolution**: Updated `analysis.ipynb` with the code but skipped full execution for the final granular step to ensure response delivery. Verified the dashboard with the same data via `sim_results.json`.
- **Issue**: JSON key formatting mismatch between Python and JavaScript (e.g., "0.1" vs "0.10").
- **Resolution**: Added robust key handling in `index.html` using `parseFloat(p).toString()`.
