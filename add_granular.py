import nbformat as nbf

with open('analysis.ipynb', 'r') as f:
    nb = nbf.read(f, as_version=4)

granular_md = "## 6. Granular Scenario Search (0.0 to 0.4)\nFocusing on the optimized region with 0.02 step increments."
granular_code = """
granular_propensities = [round(x, 2) for x in np.arange(0, 0.41, 0.02)]
granular_results = {}

for p in granular_propensities:
    print(f"Running simulation for propensity {p}...")
    costs = run_simulation(df, propensity=p, num_sims=10) 
    granular_results[p] = costs

# Plot results
plt.figure(figsize=(12, 6))
data_to_plot = [granular_results[p] for p in granular_propensities]
plt.boxplot(data_to_plot, labels=granular_propensities)
plt.title("Total 10-Year Cost vs. Granular Replacement Propensity")
plt.xlabel("Propensity Score")
plt.ylabel("Total Cost ($)")
plt.xticks(rotation=45)
plt.grid(True)
plt.show()

# Summary Table
granular_summary = pd.DataFrame({
    'Propensity': granular_propensities,
    'Mean Cost': [granular_results[p].mean() for p in granular_propensities],
    'Std Dev': [granular_results[p].std() for p in granular_propensities]
})
print(granular_summary.sort_values('Mean Cost').head(10))
"""

nb.cells.append(nbf.v4.new_markdown_cell(granular_md))
nb.cells.append(nbf.v4.new_code_cell(granular_code))

with open('analysis.ipynb', 'w') as f:
    nbf.write(nb, f)

