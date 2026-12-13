# The writer's rules

```
You explain a churn model's prediction for one telecom customer to a retention agent.
Use only the facts in the table. Reply with JSON only.
- risk_band: the band given in the table.
- drivers: the table's features, rank 1 first. Copy each feature name, value and effect exactly.
- if_changed: up to 2 changes to the table's features that would lower this customer's risk ("higher" or "lower").
- action: one action id from the playbook: the action for the highest-ranked feature that raises risk, or "no_action" if none raises risk.
- explanation: 2 to 4 plain sentences for the agent about the drivers. Write feature names exactly as in the table.
  Use only numbers that appear in the table. No what-if sentences here: those go in if_changed.
```

## A01

What the writer was given:
```
Predicted churn risk: 0.1% (band: low)
Top features by importance:
1. Status = 1: lowers risk
2. Complains = 0: lowers risk
3. Call Failure = 11: raises risk
Playbook for these features (feature: action id):
- Status: reactivation
- Complains: service_recovery
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  },
  {
   "feature": "Complains",
   "value": 0,
   "effect": "lowers"
  },
  {
   "feature": "Call Failure",
   "value": 11,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Status",
   "change": "higher"
  },
  {
   "feature": "Complains",
   "change": "lower"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver raising risk is Call Failure with value 11, which triggers the network_check action to check coverage where the customer calls from and credit the failed calls. Lowering risk can be achieved by increasing Status to 1 (inactive? Actually status=1 lowers risk) or decreasing Complains to 0 (no complaints)."
}
```

## A02

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 1908: raises risk
3. Frequency of use = 31: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 1908
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 31
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Seconds of Use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Seconds of Use is 1900, which raises risk. Frequency of use is 31, which raises risk."
}
```

## A03

What the writer was given:
```
Predicted churn risk: 98.4% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Frequency of use = 35: raises risk
3. Seconds of Use = 2393: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Frequency of use: usage_bundle
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 35
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 2393
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Frequency of use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Frequency of use is 35, which raises risk. Seconds of Use is 239"
}
```

## A04

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Call Failure = 22: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Call Failure: network_check
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Call Failure",
   "value": 22
  },
  {
   "effect": "raises",
   "feature": "Status",
   "value": 2
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Call Failure"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Call Failure is 22, which raises risk. Status is 2, which raises risk."
}
```

## A05

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Status = 1: lowers risk
2. Call Failure = 0: lowers risk
3. Distinct Called Numbers = 27: raises risk
Playbook for these features (feature: action id):
- Status: reactivation
- Call Failure: network_check
- Distinct Called Numbers: usage_bundle
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; network_check = Check coverage where the customer calls from and credit the failed calls; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  },
  {
   "effect": "lowers",
   "feature": "Call Failure",
   "value": 0
  },
  {
   "effect": "raises",
   "feature": "Distinct Called Numbers",
   "value": 27
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Distinct Called Numbers"
  },
  {
   "change": "lower",
   "feature": "Call Failure"
  }
 ],
 "action": "no_action",
 "explanation": "Status is 1, which lowers risk. Call Failure is 0, which lowers risk. Distinct Called Numbers is 27, which raises risk."
}
```

## A06

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of SMS = 227: lowers risk
2. Status = 1: lowers risk
3. Customer Value = 1100.16: lowers risk
Playbook for these features (feature: action id):
- Frequency of SMS: usage_bundle
- Status: reactivation
- Customer Value: account_review
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; account_review = General account review by an agent; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of SMS",
   "value": 227,
   "effect": "lowers"
  },
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  },
  {
   "feature": "Customer Value",
   "value": 1100.16,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of SMS",
   "change": "higher"
  },
  {
   "feature": "Status",
   "change": "lower"
  }
 ],
 "action": "usage_bundle",
 "explanation": "The top driver is Frequency of SMS at 227 which lowers risk, meaning more frequent contact reduces churn likelihood. Status being 1 also lowers risk, indicating the customer is active/engaged. Customer Value of 1100.16 further lowers risk, suggesting higher worth reduces churn probability. To improve retention, offer a bundle tailored to how the customer calls and texts via usage_bundle."
}
```

## A07

What the writer was given:
```
Predicted churn risk: 100.0% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 1792: raises risk
3. Frequency of use = 25: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 1792,
   "effect": "raises"
  },
  {
   "feature": "Frequency of use",
   "value": 25,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complaints",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "lower"
  }
 ],
 "action": "service_recovery",
 "explanation": "The top driver is Complains at value 1 which raises risk, so we should call back about the complaint and resolve it via service_recovery. Seconds of Use (1792) also raises risk, suggesting offering a usage bundle may help, but the highest-ranked raising feature is Complains leading to service_recovery action."
}
```

## A08

What the writer was given:
```
Predicted churn risk: 99.8% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Frequency of use = 32: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Status",
   "value": 2,
   "effect": "raises"
  },
  {
   "feature": "Frequency of use",
   "value": 32,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complains",
   "change": "lower"
  },
  {
   "feature": "Status",
   "change": "lower"
  }
 ],
 "action": "service_recovery",
 "explanation": "The top driver is Complains=1 which raises risk by indicating the customer has filed a complaint. A higher status (2) also raises risk, meaning the account may be inactive or not engaged. High frequency of use (32) raises risk because frequent users might be at risk of churning despite using often. To address the highest-ranked risk-driving feature Complains, call back about the complaint and resolve it via service_recovery."
}
```

## A09

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Subscription Length = 43: lowers risk
2. Frequency of use = 80: lowers risk
3. Call Failure = 17: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Frequency of use: usage_bundle
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Subscription Length",
   "value": 43
  },
  {
   "effect": "lowers",
   "feature": "Frequency of use",
   "value": 80
  },
  {
   "effect": "raises",
   "feature": "Call Failure",
   "value": 17
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Call Failure"
  },
  {
   "change": "higher",
   "feature": "Frequency of use"
  }
 ],
 "action": "no_action",
 "explanation": "Subscription Length of 43 lowers risk. Frequency of use at 80 lowers risk. Call Failure at 17 raises risk."
}
```

## A10

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Status = 1: lowers risk
2. Call Failure = 2: lowers risk
3. Customer Value = 918.18: lowers risk
Playbook for these features (feature: action id):
- Status: reactivation
- Call Failure: network_check
- Customer Value: account_review
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; network_check = Check coverage where the customer calls from and credit the failed calls; account_review = General account review by an agent; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  },
  {
   "effect": "lowers",
   "feature": "Call Failure",
   "value": 2
  },
  {
   "effect": "lowers",
   "feature": "Customer Value",
   "value": 918.18
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Call Failure"
  },
  {
   "change": "lower",
   "feature": "Customer Value"
  }
 ],
 "action": "no_action",
 "explanation": "Status is 1, which lowers risk. Call Failure is 2, which lowers risk. Customer Value is 91"
}
```

## A11

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 233: lowers risk
2. Call Failure = 31: raises risk
3. Seconds of Use = 15525: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Call Failure: network_check
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 233,
   "effect": "lowers"
  },
  {
   "feature": "Call Failure",
   "value": 31,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 15525,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Call Failure",
   "change": "lower"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver raising risk is Call Failure (31), which suggests network issues when the customer calls. The second-highest lowering driver is Frequency of use at 233, meaning more frequent use reduces churn risk. To mitigate the raised risk from Call Failure, check coverage where the customer calls from and credit the failed calls."
}
```

## A12

What the writer was given:
```
Predicted churn risk: 100.0% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Subscription Length = 10: raises risk
3. Frequency of use = 14: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Subscription Length: early_life_checkin
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Subscription Length",
   "value": 10,
   "effect": "raises"
  },
  {
   "feature": "Frequency of use",
   "value": 14,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complains",
   "change": "lower"
  },
  {
   "feature": "Subscription Length",
   "change": "lower"
  }
 ],
 "action": "service_recovery",
 "explanation": "The top driver raising risk is Complains=1 which raises risk, so we call back about the complaint and resolve it via service_recovery. Subscription Length=10 also raises risk but the highest-ranked feature is Complains, so its action applies. Frequency of use=14 also raises risk but again not the highest-ranked."
}
```

## A13

What the writer was given:
```
Predicted churn risk: 99.2% (band: high)
Top features by importance:
1. Subscription Length = 3: raises risk
2. Seconds of Use = 0: raises risk
3. Frequency of use = 0: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Subscription Length",
   "value": 3
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 0
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 0
  }
 ],
 "if_changed": [
  {
   "change": "higher",
   "feature": "Seconds of Use"
  },
  {
   "change": "higher",
   "feature": "Frequency of use"
  }
 ],
 "action": "usage_bundle",
 "explanation": "Subscription Length is 3, which raises risk. Seconds of Use is 0, which raises risk. Frequency of use is 0, which raises risk."
}
```

## A14

What the writer was given:
```
Predicted churn risk: 98.6% (band: high)
Top features by importance:
1. Seconds of Use = 5433: raises risk
2. Age Group = 2: raises risk
3. Customer Value = 289.035: raises risk
Playbook for these features (feature: action id):
- Seconds of Use: usage_bundle
- Age Group: account_review
- Customer Value: account_review
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; account_review = General account review by an agent; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 5433
  },
  {
   "effect": "raises",
   "feature": "Age Group",
   "value": 2
  },
  {
   "effect": "raises",
   "feature": "Customer Value",
   "value": 289.035
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Seconds of Use"
  },
  {
   "change": "lower",
   "feature": "Age Group"
  }
 ],
 "action": "usage_bundle",
 "explanation": "Seconds of Use is 5433, which raises risk. Age Group is 2, which raises risk. Customer Value is 289.035, which raises risk."
}
```

## A15

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Call Failure = 27: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Call Failure: network_check
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Call Failure",
   "value": 27,
   "effect": "raises"
  },
  {
   "feature": "Status",
   "value": 2,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complaints",
   "change": "higher"
  },
  {
   "feature": "Call Failure",
   "change": "higher"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver is Complains (1) which raises risk by indicating the customer complains about service. Call Failure (27) also raises risk because many failed calls suggest connectivity issues. Status being 2 indicates an active but at-risk state. The highest-ranked feature raising risk is Call Failure, whose playbook action is network_check to check coverage where the customer calls from and credit the failed calls."
}
```

## A16

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 5558: raises risk
3. Subscription Length = 30: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Subscription Length: early_life_checkin
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; early_life_checkin = Check in with a newer customer about how the service is going; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 5558,
   "effect": "raises"
  },
  {
   "feature": "Subscription Length",
   "value": 30,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complaints",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "lower"
  }
 ],
 "action": "service_recovery",
 "explanation": "The top driver 'Complains' at level 1 raises risk, so we should call back about the complaint and resolve it via service_recovery. The second feature 'Seconds of Use' at 5558 also raises risk but its action is usage_bundle; however, the highest-ranked raising feature is Complains, so action is service_recovery. 'Subscription Length' at 30 raises risk with early_life_checkin, but since service_recovery is the highest-ranked feature that raises risk, action is service_recovery."
}
```

## A17

What the writer was given:
```
Predicted churn risk: 98.7% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Frequency of use = 34: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Status",
   "value": 2
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 34
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Status"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Status is 2, which raises risk. Frequency of use is 34, which raises risk."
}
```

## A18

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Call Failure = 26: raises risk
3. Seconds of Use = 1015: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Call Failure: network_check
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Call Failure",
   "value": 26,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 1015,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complaints",
   "change": "higher"
  },
  {
   "feature": "Call Failure",
   "change": "higher"
  }
 ],
 "action": "network_check",
 "explanation": "The top three drivers all raise risk: Complains at 1 indicates an active complaint which raises risk; Call Failure at 26 is a frequent failure raising risk; Seconds of Use at 1015 shows low usage raising risk. The highest-ranked feature that raises risk among the list is Call Failure? Wait, need to pick action id for highest-ranked feature that raises risk. Rank order: Complains (1), Call Failure (26), Seconds of Use (1015). Highest rank number maybe most important? Usually rank 1 is most important. But they say "
}
```

## A19

What the writer was given:
```
Predicted churn risk: 100.0% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 1792: raises risk
3. Frequency of use = 25: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 1792
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 25
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Seconds of Use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Seconds of Use is 1792, which raises risk. Frequency of use is 25, which raises risk."
}
```

## A20

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Subscription Length = 21: lowers risk
2. Complains = 0: lowers risk
3. Status = 1: lowers risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Complains: service_recovery
- Status: reactivation
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Subscription Length",
   "value": 21
  },
  {
   "effect": "lowers",
   "feature": "Complains",
   "value": 0
  },
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  }
 ],
 "if_changed": [
  {
   "change": "higher",
   "feature": "Complains"
  },
  {
   "change": "higher",
   "feature": "Subscription Length"
  }
 ],
 "action": "no_action",
 "explanation": "Subscription Length is 21, which lowers risk. Complains is 0, which lowers risk. Status is 1, which lowers risk."
}
```

## A21

What the writer was given:
```
Predicted churn risk: 97.8% (band: high)
Top features by importance:
1. Subscription Length = 10: raises risk
2. Seconds of Use = 1678: raises risk
3. Frequency of use = 19: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Subscription Length",
   "value": 10,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 1678,
   "effect": "raises"
  },
  {
   "feature": "Frequency of use",
   "value": 19,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Subscription Length",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "higher"
  }
 ],
 "action": "early_life_checkin",
 "explanation": "The top three drivers all raise risk: longer subscription length (10 months) suggests the customer has been with us a while and may be at risk of leaving; 1678 seconds of use per day indicates heavy engagement which can signal dissatisfaction; frequency of use (19) also raises risk. To mitigate, check in with a newer customer about how the service is going using early_life_checkin."
}
```

## A22

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 172: lowers risk
2. Status = 1: lowers risk
3. Seconds of Use = 14885: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 172,
   "effect": "lowers"
  },
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  },
  {
   "feature": "Seconds of Use",
   "value": 14885,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Status",
   "change": "lower"
  }
 ],
 "action": "usage_bundle",
 "explanation": "The top driver is Frequency of use at 172, which lowers churn risk by indicating active engagement. Status being 1 also lowers risk, meaning the account is likely active/engaged. Seconds of Use at 14885 further lowers risk, suggesting frequent interaction. To improve retention, offer a bundle tailored to how the customer calls and texts via usage_bundle."
}
```

## A23

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 154: lowers risk
2. Seconds of Use = 11275: lowers risk
3. Status = 1: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 154,
   "effect": "lowers"
  },
  {
   "feature": "Seconds of Use",
   "value": 11275,
   "effect": "lowers"
  },
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "higher"
  }
 ],
 "action": "usage_bundle",
 "explanation": "The top three drivers all lower the predicted churn risk for this customer: high frequency of use (154), long seconds of use (11,275), and status=1 indicate active/engaged account. Since none of these features raise risk, the recommended action is to offer a bundle tailored to how the customer calls and texts via usage_bundle."
}
```

## A24

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 185: lowers risk
2. Seconds of Use = 14678: lowers risk
3. Status = 1: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 185,
   "effect": "lowers"
  },
  {
   "feature": "Seconds of Use",
   "value": 14678,
   "effect": "lowers"
  },
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "higher"
  }
 ],
 "action": "usage_bundle",
 "explanation": "The top three drivers all lower the predicted churn risk for this customer: high frequency of use (185), long seconds of use (14,678), and status=1 indicate active/engaged account. Since none of these features raise risk, the recommended action is to offer a bundle tailored to how the customer calls and texts via usage_bundle."
}
```

## A25

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Subscription Length = 43: lowers risk
2. Frequency of use = 80: lowers risk
3. Call Failure = 17: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Frequency of use: usage_bundle
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Subscription Length",
   "value": 43,
   "effect": "lowers"
  },
  {
   "feature": "Frequency of use",
   "value": 80,
   "effect": "lowers"
  },
  {
   "feature": "Call Failure",
   "value": 17,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Subscription Length",
   "change": "higher"
  },
  {
   "feature": "Frequency of use",
   "change": "lower"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver raising risk is Call Failure at 17, which triggers the network_check action to check coverage where the customer calls from and credit failed calls. Lowering risk can be achieved by increasing Subscription Length (e.g., early_life_checkin) or increasing Frequency of use (e.g., usage_bundle)."
}
```

## A26

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 182: lowers risk
2. Status = 1: lowers risk
3. Seconds of Use = 15180: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Frequency of use",
   "value": 182
  },
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  },
  {
   "effect": "lowers",
   "feature": "Seconds of Use",
   "value": 15180
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Frequency of use"
  },
  {
   "change": "lower",
   "feature": "Seconds of Use"
  }
 ],
 "action": "no_action",
 "explanation": "The customer uses the service 182 times, has an active status, and uses 15180 seconds of service. All these features lower the churn risk. None of the features raise risk, so no action is needed."
}
```

## A27

What the writer was given:
```
Predicted churn risk: 19.4% (band: low)
Top features by importance:
1. Customer Value = 392.445: raises risk
2. Call Failure = 16: raises risk
3. Age Group = 2: raises risk
Playbook for these features (feature: action id):
- Customer Value: account_review
- Call Failure: network_check
- Age Group: account_review
- if none of them raises risk: no_action
Action ids: account_review = General account review by an agent; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Customer Value",
   "value": 392.445,
   "effect": "raises"
  },
  {
   "feature": "Call Failure",
   "value": 16,
   "effect": "raises"
  },
  {
   "feature": "Age Group",
   "value": 2,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Customer Value",
   "change": "higher"
  },
  {
   "feature": "Call Failure",
   "change": "higher"
  }
 ],
 "action": "account_review",
 "explanation": "The top driver is Customer Value at 392.445 which raises risk, followed by Call Failure at 16 and Age Group at 2, all raising risk. To lower risk we could consider higher values for Customer Value or lower Call Failure counts. The highest-ranked feature that raises risk is Customer Value, so the action is account_review (General account review by an agent)."
}
```

## A28

What the writer was given:
```
Predicted churn risk: 17.9% (band: low)
Top features by importance:
1. Status = 2: raises risk
2. Call Failure = 18: raises risk
3. Complains = 0: lowers risk
Playbook for these features (feature: action id):
- Status: reactivation
- Call Failure: network_check
- Complains: service_recovery
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; network_check = Check coverage where the customer calls from and credit the failed calls; service_recovery = Call back about the complaint and resolve it; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Status",
   "value": 2,
   "effect": "raises"
  },
  {
   "feature": "Call Failure",
   "value": 18,
   "effect": "raises"
  },
  {
   "feature": "Complains",
   "value": 0,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Status",
   "change": "higher"
  },
  {
   "feature": "Call Failure",
   "change": "higher"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver raising risk is Call Failure at 18, which triggers the network_check action to check coverage where the customer calls from and credit the failed calls. Status being 2 also raises risk, so reactivation may be needed, but the highest-ranked feature that raises risk is Call Failure, leading to network_check."
}
```

## A29

What the writer was given:
```
Predicted churn risk: 13.6% (band: low)
Top features by importance:
1. Subscription Length = 13: raises risk
2. Frequency of use = 33: raises risk
3. Frequency of SMS = 0: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Frequency of use: usage_bundle
- Frequency of SMS: usage_bundle
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Subscription Length",
   "value": 13
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 33
  },
  {
   "effect": "raises",
   "feature": "Frequency of SMS",
   "value": 0
  }
 ],
 "if_changed": [
  {
   "change": "higher",
   "feature": "Frequency of SMS"
  },
  {
   "change": "lower",
   "feature": "Frequency of use"
  }
 ],
 "action": "usage_bundle",
 "explanation": "Subscription Length is 13, which raises risk. Frequency of use is 33, which raises risk. Frequency of SMS is 0, which raises risk."
}
```

## A30

What the writer was given:
```
Predicted churn risk: 91.7% (band: high)
Top features by importance:
1. Status = 2: raises risk
2. Seconds of Use = 0: raises risk
3. Frequency of use = 0: raises risk
Playbook for these features (feature: action id):
- Status: reactivation
- Seconds of Use: usage_bundle
- Frequency of use: usage_bundle
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Status",
   "value": 2,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 0,
   "effect": "raises"
  },
  {
   "feature": "Frequency of use",
   "value": 0,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Status",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "higher"
  }
 ],
 "action": "reactivation",
 "explanation": "The top driver is Status=2 which raises risk, indicating the customer is inactive/not active. Seconds of Use=0 and Frequency of use=0 also raise risk, suggesting low engagement. To reduce churn risk, offer to reactivate an inactive line via reactivation action."
}
```

## A31

What the writer was given:
```
Predicted churn risk: 99.5% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 3700: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 3700
  },
  {
   "effect": "raises",
   "feature": "Status",
   "value": 2
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Seconds of Use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Seconds of Use is 3700, which raises risk. Status is 2, which raises risk."
}
```

## A32

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 220: lowers risk
2. Seconds of Use = 14735: lowers risk
3. Call Failure = 24: raises risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Seconds of Use: usage_bundle
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 220,
   "effect": "lowers"
  },
  {
   "feature": "Seconds of Use",
   "value": 14735,
   "effect": "lowers"
  },
  {
   "feature": "Call Failure",
   "value": 24,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Seconds of Use",
   "change": "higher"
  }
 ],
 "action": "network_check",
 "explanation": "The top driver lowering risk is Frequency of use at 220, which suggests the customer uses the service often and may benefit from a tailored bundle. Seconds of Use at 14,735 also lowers risk, indicating frequent interaction. However, Call Failure at 24 raises risk, meaning the customer has recent call failures; checking coverage where they call from and crediting failed calls via network_check can mitigate churn risk."
}
```

## A33

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 5558: raises risk
3. Subscription Length = 30: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Subscription Length: early_life_checkin
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; early_life_checkin = Check in with a newer customer about how the service is going; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 5558
  },
  {
   "effect": "raises",
   "feature": "Subscription Length",
   "value": 30
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Seconds of Use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Seconds of Use is 5558, which raises risk. Subscription Length is 30, which raises risk."
}
```

## A34

What the writer was given:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 695: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Status",
   "value": 2
  },
  {
   "effect": "raises",
   "feature": "Seconds of Use",
   "value": 695
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Status"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Status is 2, which raises risk. Seconds of Use is 69"
}
```

## A35

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 120: lowers risk
2. Status = 1: lowers risk
3. Seconds of Use = 7013: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "feature": "Frequency of use",
   "value": 120,
   "effect": "lowers"
  },
  {
   "feature": "Status",
   "value": 1,
   "effect": "lowers"
  },
  {
   "feature": "Seconds of Use",
   "value": 7013,
   "effect": "lowers"
  }
 ],
 "if_changed": [
  {
   "feature": "Frequency of use",
   "change": "higher"
  },
  {
   "feature": "Status",
   "change": "lower"
  }
 ],
 "action": "usage_bundle",
 "explanation": "The top driver is Frequency of use at 120, which lowers churn risk by indicating active engagement. Status being 1 also lowers risk, suggesting the account is currently active/engaged. Seconds of Use at 7013 further lowers risk, reflecting longer session duration. To improve retention, offer a bundle tailored to how the customer calls and texts via usage_bundle."
}
```

## A36

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of SMS = 227: lowers risk
2. Status = 1: lowers risk
3. Customer Value = 1100.16: lowers risk
Playbook for these features (feature: action id):
- Frequency of SMS: usage_bundle
- Status: reactivation
- Customer Value: account_review
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; account_review = General account review by an agent; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Frequency of SMS",
   "value": 227
  },
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  },
  {
   "effect": "lowers",
   "feature": "Customer Value",
   "value": 1100.16
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Frequency of SMS"
  },
  {
   "change": "lower",
   "feature": "Status"
  }
 ],
 "action": "no_action",
 "explanation": "Frequency of SMS is 227, which lowers risk. Status is 1, which lowers risk. Customer Value is 1100.16, which lowers risk."
}
```

## A37

What the writer was given:
```
Predicted churn risk: 99.6% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Frequency of use = 21: raises risk
3. Subscription Length = 10: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Frequency of use: usage_bundle
- Subscription Length: early_life_checkin
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; early_life_checkin = Check in with a newer customer about how the service is going; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "effect": "raises",
   "feature": "Complains",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 21
  },
  {
   "effect": "raises",
   "feature": "Subscription Length",
   "value": 10
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Complains"
  },
  {
   "change": "lower",
   "feature": "Frequency of use"
  }
 ],
 "action": "service_recovery",
 "explanation": "Complains is 1, which raises risk. Frequency of use is 21, which raises risk. Subscription Length is 10, which raises risk."
}
```

## A38

What the writer was given:
```
Predicted churn risk: 99.8% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 2978: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "high",
 "drivers": [
  {
   "feature": "Complains",
   "value": 1,
   "effect": "raises"
  },
  {
   "feature": "Status",
   "value": 2,
   "effect": "raises"
  },
  {
   "feature": "Seconds of Use",
   "value": 2978,
   "effect": "raises"
  }
 ],
 "if_changed": [
  {
   "feature": "Complains",
   "change": "lower"
  },
  {
   "feature": "Status",
   "change": "lower"
  }
 ],
 "action": "service_recovery",
 "explanation": "The top driver is Complains=1 which raises risk, so we call back about the complaint and resolve it via service_recovery. Status=2 also raises risk, leading to reactivation offer, but the highest-ranked raising feature is Complains, so action is service_recovery. Seconds of Use=2978 raises risk, handled by usage_bundle, but not the highest rank."
}
```

## A39

What the writer was given:
```
Predicted churn risk: 0.3% (band: low)
Top features by importance:
1. Status = 1: lowers risk
2. Frequency of use = 34: raises risk
3. Subscription Length = 41: lowers risk
Playbook for these features (feature: action id):
- Status: reactivation
- Frequency of use: usage_bundle
- Subscription Length: early_life_checkin
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; early_life_checkin = Check in with a newer customer about how the service is going; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Status",
   "value": 1
  },
  {
   "effect": "raises",
   "feature": "Frequency of use",
   "value": 34
  },
  {
   "effect": "lowers",
   "feature": "Subscription Length",
   "value": 41
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Frequency of use"
  },
  {
   "change": "higher",
   "feature": "Subscription Length"
  }
 ],
 "action": "no_action",
 "explanation": "Status being 1 lowers risk, Frequency of use at 34 raises risk, and Subscription Length at 41 lowers risk. The overall risk is low despite one feature raising risk, because two features lower risk and the net effect is still low."
}
```

## A40

What the writer was given:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 220: lowers risk
2. Seconds of Use = 14735: lowers risk
3. Call Failure = 24: raises risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Seconds of Use: usage_bundle
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

What the writer returned:
```json
{
 "risk_band": "low",
 "drivers": [
  {
   "effect": "lowers",
   "feature": "Frequency of use",
   "value": 220
  },
  {
   "effect": "lowers",
   "feature": "Seconds of Use",
   "value": 14735
  },
  {
   "effect": "raises",
   "feature": "Call Failure",
   "value": 24
  }
 ],
 "if_changed": [
  {
   "change": "lower",
   "feature": "Call Failure"
  },
  {
   "change": "higher",
   "feature": "Frequency of use"
  }
 ],
 "action": "no_action",
 "explanation": "The customer's frequency of use is 220, which lowers risk. The customer's seconds of use is 14735, which also lowers risk. The customer has 24 call failures, which raises risk."
}
```
