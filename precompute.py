import pandas as pd
import numpy as np
import joblib
import json

# Load models and data
df = pd.read_csv("market_pipe_thickness_loss_dataset.csv")
clf = joblib.load('condition_model.joblib')
model_features = joblib.load('model_features.joblib')
reg_models = joblib.load('degradation_models.joblib')

def estimate_costs(row, segment_length_m=100):
    material_factors = {'Carbon Steel': 2.0, 'Stainless Steel': 5.0, 'PVC': 0.5, 'HDPE': 0.8, 'Fiberglass': 1.5}
    grade_factors = {'API 5L X65': 1.2, 'API 5L X52': 1.1, 'ASTM A333 Grade 6': 1.1, 'ASTM A106 Grade B': 1.0, 'API 5L X42': 1.0}
    base_m_factor = material_factors.get(row['Material'], 1.0)
    grade_factor = grade_factors.get(row['Grade'], 1.0)
    replace_cost = base_m_factor * row['Pipe_Size_mm'] * segment_length_m * grade_factor
    repair_cost = 10000 + 0.1 * replace_cost
    return replace_cost, repair_cost

df[['Replace_Cost', 'Repair_Cost']] = df.apply(lambda r: pd.Series(estimate_costs(r)), axis=1)

def run_detailed_simulation(propensity, years=10, num_sims=20):
    # num_sims=20 for speed in precomputation
    yearly_data = []
    
    for s in range(num_sims):
        sim_df = df.copy()
        for year in range(1, years + 1):
            sim_df['Time_Years'] += 1
            
            categorical_features = ['Material', 'Grade']
            reg_features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 'Time_Years']
            X_reg = pd.get_dummies(sim_df[reg_features + categorical_features])
            for target, model in reg_models.items():
                sim_df[target] = model.predict(X_reg)
            
            X_cond = pd.get_dummies(sim_df[['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 
                                           'Corrosion_Impact_Percent', 'Thickness_Loss_mm', 'Material_Loss_Percent', 
                                           'Time_Years', 'Material', 'Grade']])
            for col in model_features:
                if col not in X_cond.columns: X_cond[col] = 0
            X_cond = X_cond[model_features]
            
            is_critical_prob = clf.predict_proba(X_cond)[:, 1]
            p_failure = is_critical_prob * 0.25 + (1 - is_critical_prob) * 0.03
            
            failed = np.random.random(len(sim_df)) < p_failure
            cb_score = p_failure * (sim_df['Replace_Cost'] / sim_df['Repair_Cost'])
            threshold = 1e10 if propensity == 0 else (1.0 / propensity)
            
            to_replace = (failed) & (cb_score > threshold)
            to_repair = (failed) & (~to_replace)
            
            cost = (to_replace * sim_df['Replace_Cost']).sum() + (to_repair * sim_df['Repair_Cost']).sum()
            num_failures = failed.sum()
            num_critical = (is_critical_prob > 0.5).sum()
            
            yearly_data.append({
                'sim': s,
                'year': year,
                'cost': float(cost),
                'failures': int(num_failures),
                'critical_count': int(num_critical)
            })
            
            if to_replace.any():
                sim_df.loc[to_replace, 'Time_Years'] = 0
                sim_df.loc[to_replace, 'Corrosion_Impact_Percent'] = 0
                sim_df.loc[to_replace, 'Thickness_Loss_mm'] = 0
                sim_df.loc[to_replace, 'Material_Loss_Percent'] = 0
                
    return yearly_data

propensities = [round(x, 2) for x in np.arange(0, 0.41, 0.02)]
all_results = {}

for p in propensities:
    print(f"Precomputing propensity {p}...")
    all_results[p] = run_detailed_simulation(p)

with open('sim_results.json', 'w') as f:
    json.dump(all_results, f)
print("Done precomputing.")
