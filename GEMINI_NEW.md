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
Deliver a polished, multi-tab web dashboard (`index.html`).
1.  **UI**: Use Bootstrap for layout and a clean, professional design (e.g., dark header, card-based components).
2.  **Navigation**: Implement a tabbed interface with the following views:
    *   **Simulation**: Core scenario planning with a propensity slider (0.0–0.4 grid). Include Plotly charts for Yearly/Cumulative Costs, Yearly Failures, and System Health (Critical pipe count).
    *   **Pipe Decay**: Interactive visualization of degradation regression models. Include a dropdown to select different `Material` types and show predicted 20-year decay curves for Corrosion, Thickness Loss, and Material Loss.
    *   **Raw Data Sample**: A responsive table displaying a random 20-row sample of the source dataset.
    *   **Model Insights**: A summary of model performance (AUROC) and a visualization of **Feature Importance** (e.g., horizontal bar chart) for the Condition Classifier.
3.  **Portability**: Embed all precomputed simulation results, decay curves, importance scores, and sample data as a JSON object within the HTML file to ensure the dashboard functions via the `file://` protocol without CORS issues.

## Phase 6: Finalization
1.  Ensure `analysis.ipynb` is fully executed and documented.
2.  Provide a screenshot of the dashboard (`final_dashboard.png`).
3.  Final git commit with all artifacts: notebook, models (`.joblib`), data, and dashboard.
