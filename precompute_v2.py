import pandas as pd
import numpy as np
import joblib
import json

# Load models and data
df = pd.read_csv("market_pipe_thickness_loss_dataset.csv")
clf = joblib.load('condition_model.joblib')
model_features = joblib.load('model_features.joblib')
reg_models = joblib.load('degradation_models.joblib')

# 1. Sample Data (20 rows)
sample_data = df.sample(20).to_dict(orient='records')

# 2. Pipe Decay Curves
# For each material, we'll create a "typical" pipe and predict its decay over 20 years
materials = df['Material'].unique()
decay_curves = {}

# Use median values for other features
median_vals = df.median()

for mat in materials:
    curve = []
    # Create a dummy row for this material
    temp_row = {
        'Pipe_Size_mm': median_vals['Pipe_Size_mm'],
        'Thickness_mm': median_vals['Thickness_mm'],
        'Max_Pressure_psi': median_vals['Max_Pressure_psi'],
        'Temperature_C': median_vals['Temperature_C'],
        'Material': mat,
        'Grade': df[df['Material'] == mat]['Grade'].iloc[0] # Just pick first grade for that material
    }
    
    for yr in range(1, 21):
        test_df = pd.DataFrame([temp_row])
        test_df['Time_Years'] = yr
        
        # Prepare for regression (dummies)
        reg_features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 'Time_Years', 'Material', 'Grade']
        X_reg = pd.get_dummies(test_df[reg_features])
        # Align dummies manually (simplistic but works for our set)
        # Note: In production we'd use a saved scaler/encoder, but here we just need relative decay.
        # To make it robust, we'll just use the trained models' feature names.
        
        results = {'year': yr}
        for target, model in reg_models.items():
            # Align features for the specific regressor
            X_model = pd.DataFrame(0, index=[0], columns=model.feature_names_in_)
            for col in X_reg.columns:
                if col in X_model.columns:
                    X_model[col] = X_reg[col].values
            results[target] = float(model.predict(X_model)[0])
        curve.append(results)
    decay_curves[mat] = curve

# 3. Model Insights (Feature Importance)
importances = clf.feature_importances_
feature_imp = sorted(zip(model_features, [float(x) for x in importances]), key=lambda x: x[1], reverse=True)[:10]

# 4. Scenario Planning (Reuse the logic from previous precompute or just reload sim_results if it exists)
# Let's just bundle everything into one big JSON for simplicity
with open('sim_results.json', 'r') as f:
    sim_results = json.load(f)

ui_data = {
    'sample': sample_data,
    'decay': decay_curves,
    'importance': feature_imp,
    'simulations': sim_results
}

with open('ui_data.json', 'w') as f:
    json.dump(ui_data, f)
print("ui_data.json created.")
