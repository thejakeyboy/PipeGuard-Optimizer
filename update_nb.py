import nbformat as nbf

# Load the notebook
with open('analysis.ipynb', 'r') as f:
    nb = nbf.read(f, as_version=4)

# Define cost estimation code
cost_code = """
def estimate_costs(row, segment_length_m=100):
    material_factors = {
        'Carbon Steel': 2.0,
        'Stainless Steel': 5.0,
        'PVC': 0.5,
        'HDPE': 0.8,
        'Fiberglass': 1.5
    }
    grade_factors = {
        'API 5L X65': 1.2,
        'API 5L X52': 1.1,
        'ASTM A333 Grade 6': 1.1,
        'ASTM A106 Grade B': 1.0,
        'API 5L X42': 1.0
    }
    
    base_m_factor = material_factors.get(row['Material'], 1.0)
    grade_factor = grade_factors.get(row['Grade'], 1.0)
    
    # Replacement cost: factor * diameter * length * grade
    replace_cost = base_m_factor * row['Pipe_Size_mm'] * segment_length_m * grade_factor
    
    # Repair cost: fixed + 10% of replacement
    repair_cost = 10000 + 0.1 * replace_cost
    
    return pd.Series([replace_cost, repair_cost], index=['Replace_Cost', 'Repair_Cost'])

df[['Replace_Cost', 'Repair_Cost']] = df.apply(estimate_costs, axis=1)
print(df[['Material', 'Pipe_Size_mm', 'Replace_Cost', 'Repair_Cost']].head())
"""

# Define Condition Model code
model_code = """
# Convert Condition to binary: Critical vs. others
df['Is_Critical'] = (df['Condition'] == 'Critical').astype(int)

# Prepare features
features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 
            'Corrosion_Impact_Percent', 'Thickness_Loss_mm', 'Material_Loss_Percent', 'Time_Years']

# Encode Material and Grade
df_model = pd.get_dummies(df[features + ['Material', 'Grade']], columns=['Material', 'Grade'])

X = df_model
y = df['Is_Critical']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Classifier
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

# Evaluate
y_pred_proba = clf.predict_proba(X_test)[:, 1]
print(f"AUROC: {roc_auc_score(y_test, y_pred_proba):.4f}")
print(classification_report(y_test, clf.predict(X_test)))
"""

# Append cells
bnb.cells.append(nbf.v4.new_code_cell(cost_code))
bnb.cells.append(nbf.v4.new_markdown_cell("## 2. Condition Model\nWe build a classifier to predict if a pipe is in 'Critical' condition based on observable factors and current degradation metrics."))
bnb.cells.append(nbf.v4.new_code_cell(model_code))

# Write back
with open('analysis.ipynb', 'w') as f:
    nbf.write(nb, f)
