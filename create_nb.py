import nbformat as nbf

nb = nbf.v4.new_notebook()



# Research Cell

research_text = """# Pipeline Condition Analysis and Scenario Planning



This notebook analyzes gas pipeline condition data and performs scenario planning to compare repair vs. replacement strategies.



## 1. Cost Estimation Research Summary



Based on research, pipeline costs vary by material, diameter, and grade. Replacement costs are generally 10-20x higher than localized repairs.



### Cost Model:

- **Replacement Cost**: Calculated based on pipe diameter (mm), thickness, and material factors.

    - Carbon Steel: $2.00 / mm-dia / m

    - Stainless Steel: $5.00 / mm-dia / m

    - PVC: $0.50 / mm-dia / m

    - HDPE: $0.80 / mm-dia / m

    - Fiberglass: 
.50 / mm-dia / m

    - Grade Multipliers: API 5L X65 (1.2), X52 (1.1), Others (1.0).

- **Repair Cost**: 
0,000 (fixed) + 10% of replacement cost per unit segment (assumed 100m).

"""



# Import and Load

load_code = """import pandas as pd

import numpy as np

import matplotlib.pyplot as plt

import seaborn as sns

from sklearn.model_selection import train_test_split

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from sklearn.metrics import roc_auc_score, classification_report



df = pd.read_csv("market_pipe_thickness_loss_dataset.csv")

df.head()"""



# Cost Calculation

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



# Condition Model

model_md = "## 2. Condition Model\nWe build a classifier to predict if a pipe is in 'Critical' condition based on observable factors and current degradation metrics."

model_code = """

# Convert Condition to binary: Critical vs. Normal/Moderate

df['Is_Critical'] = (df['Condition'] == 'Critical').astype(int)



# Prepare features

# We'll use get_dummies for categorical variables

categorical_features = ['Material', 'Grade']

numeric_features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 

                   'Corrosion_Impact_Percent', 'Thickness_Loss_mm', 'Material_Loss_Percent', 'Time_Years']



X = pd.get_dummies(df[numeric_features + categorical_features])

y = df['Is_Critical']



X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)



# Train Classifier

clf = RandomForestClassifier(n_estimators=100, random_state=42)

clf.fit(X_train, y_train)



# Evaluate



y_pred_proba = clf.predict_proba(X_test)[:, 1]



print(f"AUROC: {roc_auc_score(y_test, y_pred_proba):.4f}")



print(classification_report(y_test, clf.predict(X_test)))







# Save model for later use in simulation

import joblib

joblib.dump(clf, 'condition_model.joblib')

joblib.dump(X.columns.tolist(), 'model_features.joblib')

"""



# Regression Models for Degradation

regression_md = "## 3. Regression Models for Degradation\nTo simulate the future, we need to predict how `Corrosion_Impact_Percent`, `Thickness_Loss_mm`, and `Material_Loss_Percent` increase over time."

regression_code = """



targets = ['Corrosion_Impact_Percent', 'Thickness_Loss_mm', 'Material_Loss_Percent']

reg_models = {}



# Simple approach: predict delta or next value based on Time_Years and other factors

# Since the dataset is a snapshot, we'll model these as a function of Time and other static factors

for target in targets:

    print(f"Training regressor for {target}...")

    # Use features excluding other time-dependent targets to avoid leakage if we simulate step-by-step

    reg_features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 'Time_Years'] + categorical_features

    X_reg = pd.get_dummies(df[reg_features])

    y_reg = df[target]

    

    rf_reg = RandomForestRegressor(n_estimators=50, random_state=42)

    rf_reg.fit(X_reg, y_reg)

    reg_models[target] = rf_reg



joblib.dump(reg_models, 'degradation_models.joblib')

"""



# Assemble cells

nb.cells = [

    nbf.v4.new_markdown_cell(research_text),

    nbf.v4.new_code_cell(load_code),

    nbf.v4.new_code_cell(cost_code),

    nbf.v4.new_markdown_cell(model_md),

    nbf.v4.new_code_cell(model_code),

    nbf.v4.new_markdown_cell(regression_md),

    nbf.v4.new_code_cell(regression_code)

]

with open('analysis.ipynb', 'w') as f:
    nbf.write(nb, f)
print("analysis.ipynb created successfully.")
