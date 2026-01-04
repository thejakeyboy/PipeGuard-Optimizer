import nbformat as nbf

with open('analysis.ipynb', 'r') as f:
    nb = nbf.read(f, as_version=4)

scenario_md = "## 5. Scenario Planning\nComparing total costs over different levels of 'replacement propensity'."
scenario_code = """
propensities = [0, 0.1, 0.5, 1.0, 2.0, 5.0]
results = {}

for p in propensities:
    print(f"Running simulation for propensity {p}...")
    costs = run_simulation(df, propensity=p, num_sims=50) # 50 sims for time efficiency
    results[p] = costs

# Plot results
plt.figure(figsize=(10, 6))
data_to_plot = [results[p] for p in propensities]
plt.boxplot(data_to_plot, labels=propensities)
plt.title("Total 10-Year Cost vs. Replacement Propensity")
plt.xlabel("Propensity Score")
plt.ylabel("Total Cost ($)")
plt.grid(True)
plt.show()

# Summary Table
summary = pd.DataFrame({
    'Propensity': propensities,
    'Mean Cost': [results[p].mean() for p in propensities],
    'Std Dev': [results[p].std() for p in propensities]
})
print(summary)
"""

nb.cells.append(nbf.v4.new_markdown_cell(scenario_md))
nb.cells.append(nbf.v4.new_code_cell(scenario_code))

with open('analysis.ipynb', 'w') as f:
    nbf.write(nb, f)

