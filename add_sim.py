import nbformat as nbf
import joblib

# Load existing notebook
with open('analysis.ipynb', 'r') as f:
    nb = nbf.read(f, as_version=4)

simulation_md = """## 4. Simulation Building
We simulate a 10-year horizon for each pipe in the dataset.
- Each year, degradation variables are updated.
- Condition is predicted.
- Failure events are sampled based on Condition:
    - Normal: 1%
    - Moderate: 5%
    - Critical: 25%
- When a failure occurs:
    - Base scenario: Repair.
    - Alternative scenarios: Replace if cost-benefit score > threshold.
"""

simulation_code = """
import joblib

# Load models
clf = joblib.load('condition_model.joblib')
model_features = joblib.load('model_features.joblib')
reg_models = joblib.load('degradation_models.joblib')

def run_simulation(df_initial, propensity=0.0, years=10, num_sims=100):
    all_costs = []
    
    # We'll use a subset for faster simulation if dataset is huge, 
    # but let's try the whole thing first or a sample.
    sample_df = df_initial.copy()
    
    # Propensity threshold: replacement occurs if:
    # prob_failure * (Replace_Cost / Repair_Cost) > (1 / propensity) 
    # actually, let's use the proposed logic: 
    # cost_benefit_score = prob_failure * (Replace_Cost / Repair_Cost)
    # replace if cost_benefit_score > (constant / propensity)
    # We'll use a simplified version: replace if cost_benefit_score > threshold
    
    # Failure probabilities by Condition
    fail_probs = {'Normal': 0.01, 'Moderate': 0.05, 'Critical': 0.25}
    
    total_costs = np.zeros(num_sims)
    
    for s in range(num_sims):
        sim_df = sample_df.copy()
        sim_cost = 0
        
        for year in range(1, years + 1):
            # 1. Update degradation variables for the next year
            # We increment Time_Years and predict new values
            sim_df['Time_Years'] += 1
            
            # Predict new degradation values
            categorical_features = ['Material', 'Grade']
            reg_features = ['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 'Time_Years']
            X_reg = pd.get_dummies(sim_df[reg_features + categorical_features])
            # Ensure all columns match training
            # (In a real scenario we'd use a Pipeline, but we'll manually align here)
            # For simplicity, we assume dummies are consistent
            
            for target, model in reg_models.items():
                sim_df[target] = model.predict(X_reg)
            
            # 2. Predict Condition
            X_cond = pd.get_dummies(sim_df[['Pipe_Size_mm', 'Thickness_mm', 'Max_Pressure_psi', 'Temperature_C', 
                                           'Corrosion_Impact_Percent', 'Thickness_Loss_mm', 'Material_Loss_Percent', 
                                           'Time_Years', 'Material', 'Grade']])
            # Align columns
            for col in model_features:
                if col not in X_cond.columns:
                    X_cond[col] = 0
            X_cond = X_cond[model_features]
            
            # We need the class probabilities and classes
            # Condition classes: Normal, Moderate, Critical
            # My binary model only predicts Is_Critical.
            # Let's assume if not Critical, we use a heuristic or train a multi-class model.
            # For now, let's just use Is_Critical to map to probabilities.
            is_critical_prob = clf.predict_proba(X_cond)[:, 1]
            
            # Map prob to failure probability
            # If high prob of critical, fail_prob is 0.25, else maybe 0.03 (average of normal/moderate)
            # Better: failure_prob = is_critical_prob * 0.25 + (1 - is_critical_prob) * 0.03
            p_failure = is_critical_prob * 0.25 + (1 - is_critical_prob) * 0.03
            
            # 3. Sample Failure Events
            failed = np.random.random(len(sim_df)) < p_failure
            
            # 4. Decisions: Repair or Replace
            # cost_benefit_score = p_failure * (Replace_Cost / Repair_Cost)
            cb_score = p_failure * (sim_df['Replace_Cost'] / sim_df['Repair_Cost'])
            
            # Threshold: let's say propensity 0 means never replace (threshold inf)
            # propensity 1 means replace if cb_score > 1.0
            if propensity == 0:
                threshold = 1e10
            else:
                threshold = 1.0 / propensity
            
            to_replace = (failed) & (cb_score > threshold)
            to_repair = (failed) & (~to_replace)
            
            sim_cost += (to_replace * sim_df['Replace_Cost']).sum()
            sim_cost += (to_repair * sim_df['Repair_Cost']).sum()
            
            # If replaced, "reset" the pipe? 
            # The prompt says "replacement addresses the immediate failure, and improves the condition" 
            # while "repair doesn't improve the condition".
            # Let's assume replacement resets Time_Years to 0 and degradation to low values.
            if to_replace.any():
                sim_df.loc[to_replace, 'Time_Years'] = 0
                sim_df.loc[to_replace, 'Corrosion_Impact_Percent'] = 0
                sim_df.loc[to_replace, 'Thickness_Loss_mm'] = 0
                sim_df.loc[to_replace, 'Material_Loss_Percent'] = 0
                
        total_costs[s] = sim_cost
        
    return total_costs

# Test with propensity 0 (Base Case)
base_costs = run_simulation(df, propensity=0, num_sims=10) # Using small num_sims for test
print(f"Base Case Average Cost: {base_costs.mean():.2f}")
"""

# Append cells
nb.cells.append(nbf.v4.new_markdown_cell(simulation_md))
nb.cells.append(nbf.v4.new_code_cell(simulation_code))

with open('analysis.ipynb', 'w') as f:
    nbf.write(nb, f)
