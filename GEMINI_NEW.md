# Pipeline Integrity & Cost Optimization: Scenario Planning

This project involves modeling gas pipeline degradation, predicting failure events, and building an interactive simulation tool to optimize the decision-making process between repairing and replacing infrastructure.

## Phase 1: Environment & Research
1.  **Environment**: Use the existing system Anaconda environment. Verify that `pandas`, `numpy`, `scikit-learn`, `joblib`, and `nbformat` are available.
2.  **Git & Logging**: Initialize a git repository. Maintain a `process.md` file with a todo list, log of actions, and resolutions to any technical hurdles.
3.  **Cost Research**: Estimate the cost of *repair* vs. *replacement* for pipelines.
    *   **Replacement**: Model as a function of `Pipe_Size_mm` (diameter), `Material`, and `Grade`. Use a cost-per-mm-diameter-per-meter approach (e.g., Carbon Steel ~$2/mm-dia/m).
    *   **Repair**: Model as a combination of a fixed mobilization cost (e.g., $10k) and a percentage of the replacement cost (e.g., 10%).
    *   Summarize findings in the first cell of a new Jupyter notebook, `analysis.ipynb`.

## Phase 2: Predictive Modelling
Create models in `analysis.ipynb` using `market_pipe_thickness_loss_dataset.csv`.
1.  **Condition Classifier**:
    *   Target: Binary classification (Critical vs. Normal/Moderate).
    *   Features: All observable variables (Pressure, Temp, Material, Grade, etc.) and current degradation metrics.
    *   Evaluation: Compare at least two models (e.g., RandomForest vs. Logistic Regression) and report AUROC and Classification Report.
2.  **Degradation Regressors**:
    *   Targets: `Corrosion_Impact_Percent`, `Thickness_Loss_mm`, `Material_Loss_Percent`.
    *   Purpose: Predict how these metrics evolve as `Time_Years` increases.
    *   Requirement: These models must be able to "step" a pipe's state forward by 1 year during simulation.

## Phase 3: Monte Carlo Simulation
Build a simulation engine to evaluate costs over a 10-year horizon.
1.  **Failure Events**: In each year, a pipe has a `FAILURE_EVENT` probability based on its predicted condition:
    *   Normal: 1% | Moderate: 5% | Critical: 25%.
2.  **Decision Logic**:
    *   If a failure occurs, calculate a `cost_benefit_score`: $P(failure) \times \frac{Cost_{Replace}}{Cost_{Repair}}$.
    *   Decide to **Replace** if $cost\_benefit\_score > \frac{1}{propensity}$, otherwise **Repair**.
    *   **Replacement Impact**: Resets `Time_Years` and degradation metrics to near-zero.
    *   **Repair Impact**: Addresses the immediate failure but does not improve the pipe's underlying condition.
3.  **Execution**: Run 100 simulations per scenario to capture cost variance.

## Phase 4: Scenario Planning & Optimization
Perform a granular grid search to find the optimal replacement policy.
1.  **Grid Search**: Evaluate propensity scores from **0.0 to 0.4** with a step of **0.02**.
2.  **Analysis**: Identify the propensity value that minimizes total 10-year cumulative cost.
3.  **Visualization**: Generate boxplots in the notebook showing total cost distribution across the propensity grid.

## Phase 5: Interactive Web Visualization
Deliver a polished, single-page web dashboard (`index.html`).
1.  **UI**: Use Bootstrap for layout and Material Design principles.
2.  **Interactivity**: Provide a slider to adjust the propensity score (mapped to the 0.0–0.4 grid).
3.  **Visuals**: Use Plotly.js to display:
    *   Yearly vs. Cumulative Costs (Dual-axis bar/line chart).
    *   Average Failure Events per Year.
    *   Pipe Condition Distribution (e.g., count of Critical pipes over time).
4.  **Portability**: Embed the precomputed simulation results as a JSON object within the HTML file to avoid CORS issues and ensure the dashboard works via `file://` protocol.

## Phase 6: Finalization
1.  Ensure `analysis.ipynb` is fully executed and documented.
2.  Provide a screenshot of the dashboard (`final_dashboard.png`).
3.  Final git commit with all artifacts: notebook, models (`.joblib`), data, and dashboard.
