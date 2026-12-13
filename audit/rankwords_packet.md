## R01

The table:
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

The sentence:
> The highest-ranked feature raising risk is Call Failure, whose playbook action is network_check to check coverage where the customer calls from and credit the failed calls.

## R02

The table:
```
Predicted churn risk: 100.0% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 3180: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> Seconds of Use=3180 also raises risk, but the highest-ranked feature raising risk is Complaints, leading to service_recovery.

## R03

The table:
```
Predicted churn risk: 99.4% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 2673: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

The sentence:
> The second top driver is 'Status' at level 2 raising risk, meaning the line may be inactive or not engaged.

## R04

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 2868: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

The sentence:
> The second top driver is 'Status' at level 2 raising risk, meaning the line may be inactive or not engaged.

## R05

The table:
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

The sentence:
> The second driver 'Complains' at level 1 also raises risk by indicating service dissatisfaction.

## R06

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 2865: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

The sentence:
> The second top driver is 'Status' at level 2 raising risk because the customer is not active.

## R07

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: lowers risk
2. Call Failure = 27: lowers risk
3. Status = 2: lowers risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Call Failure: network_check
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The top driver is Call Failure at 27, which lowers risk by indicating network issues when the customer calls.

## R08

The table:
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

The sentence:
> The top driver raising risk is Subscription Length at 3 months which raises churn risk.

## R09

The table:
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

The sentence:
> The top driver raising risk is Subscription Length at 13 days, which indicates the customer has a new subscription but may not be engaged enough.

## R10

The table:
```
Predicted churn risk: 99.6% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 5703: raises risk
3. Call Failure = 13: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

The sentence:
> Since Seconds of Use also raises risk but its action is usage_bundle, we pick the highest-ranked feature that raises risk: Complains -> service_recovery.

## R11

The table:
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

The sentence:
> The top driver raising risk is 'Call Failure' at 18, which triggers the network_check action to verify coverage where the customer calls and credit failed calls.

## R12

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 3590: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

The sentence:
> The second top driver is 'Status' at level 2 raising risk, meaning the line may be inactive or not engaged.

## R13

The table:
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

The sentence:
> The top driver 'Distinct Called Numbers' of 27 raises risk, so we need to check coverage where the customer calls from and credit failed calls via network_check.

## R14

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 3115: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The top driver is Complains=1 which raises risk, so we call back about the complaint and resolve it via service_recovery.

## R15

The table:
```
Predicted churn risk: 85.3% (band: high)
Top features by importance:
1. Status = 2: raises risk
2. Frequency of use = 7: raises risk
3. Age Group = 4: raises risk
Playbook for these features (feature: action id):
- Status: reactivation
- Frequency of use: usage_bundle
- Age Group: account_review
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; account_review = General account review by an agent; no_action = No retention action
```

The sentence:
> The top driver is Status=2 which raises risk, so reactivate the line via 'Offer to reactivate an inactive line'.

## R16

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Call Failure = 26: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Call Failure: network_check
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The highest-ranked feature raising risk is Call Failure, whose playbook action is network_check to check coverage where the customer calls from and credit the failed calls.

## R17

The table:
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

The sentence:
> The top driver is Call Failure with a significance of 27, which raises risk.

## R18

The table:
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

The sentence:
> The second-highest lowering driver is 'Status' at 1 and 'Subscription Length' at 41, but since we need actions for the highest-ranked feature that raises risk, we pick 'usage_bundle'.

## R19

The table:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Frequency of use = 67: lowers risk
2. Call Failure = 0: lowers risk
3. Status = 1: lowers risk
Playbook for these features (feature: action id):
- Frequency of use: usage_bundle
- Call Failure: network_check
- Status: reactivation
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; network_check = Check coverage where the customer calls from and credit the failed calls; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The top driver is Frequency of use at 67 which lowers risk by indicating active engagement; Call Failure at 0 also lowers risk suggesting few failures; Status=1 indicates the account is active/retained.

## R20

The table:
```
Predicted churn risk: 100.0% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 3180: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The second feature 'Seconds of Use' at 3180 hours also raises risk, suggesting heavy use may indicate dissatisfaction.

## R21

The table:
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

The sentence:
> The top driver is Status = 1 which lowers risk, meaning the customer has status indicating they may be re-activated.

## R22

The table:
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

The sentence:
> The top driver raising risk is Subscription Length at 3 months which raises churn risk; second is Seconds of Use at 0 seconds raising risk; third is Frequency of use at 0 also raising risk.

## R23

The table:
```
Predicted churn risk: 99.9% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Status = 2: raises risk
3. Seconds of Use = 2865: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Status: reactivation
- Seconds of Use: usage_bundle
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; no_action = No retention action
```

The sentence:
> The second most important driver is seconds of use at 2865 seconds raising risk via usage_bundle.

## R24

The table:
```
Predicted churn risk: 26.2% (band: medium)
Top features by importance:
1. Seconds of Use = 5253: raises risk
2. Age Group = 2: raises risk
3. Subscription Length = 28: raises risk
Playbook for these features (feature: action id):
- Seconds of Use: usage_bundle
- Age Group: account_review
- Subscription Length: early_life_checkin
- if none of them raises risk: no_action
Action ids: usage_bundle = Offer a bundle that fits how the customer calls and texts; account_review = General account review by an agent; early_life_checkin = Check in with a newer customer about how the service is going; no_action = No retention action
```

The sentence:
> The top driver raising risk is 'Seconds of Use' at 5253, meaning higher usage increases predicted churn (26.2%).

## R25

The table:
```
Predicted churn risk: 99.8% (band: high)
Top features by importance:
1. Complains = 1: raises risk
2. Seconds of Use = 3485: raises risk
3. Status = 2: raises risk
Playbook for these features (feature: action id):
- Complains: service_recovery
- Seconds of Use: usage_bundle
- Status: reactivation
- if none of them raises risk: no_action
Action ids: service_recovery = Call back about the complaint and resolve it; usage_bundle = Offer a bundle that fits how the customer calls and texts; reactivation = Offer to reactivate an inactive line; no_action = No retention action
```

The sentence:
> The highest-ranked feature raising risk is Complains, whose playbook action is 'Call back about the complaint and resolve it' (service_recovery).

## R26

The table:
```
Predicted churn risk: 0.0% (band: low)
Top features by importance:
1. Subscription Length = 28: lowers risk
2. Complains = 0: lowers risk
3. Call Failure = 12: raises risk
Playbook for these features (feature: action id):
- Subscription Length: early_life_checkin
- Complains: service_recovery
- Call Failure: network_check
- if none of them raises risk: no_action
Action ids: early_life_checkin = Check in with a newer customer about how the service is going; service_recovery = Call back about the complaint and resolve it; network_check = Check coverage where the customer calls from and credit the failed calls; no_action = No retention action
```

The sentence:
> The top driver raising risk is Call Failure with value 12, which raises risk and maps to action network_check (check coverage where the customer calls from and credit the failed calls).

## R27

The table:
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

The sentence:
> The top driver is Complaints at 1 which raises risk, but the highest-ranked feature raising risk is Call Failure (27) with action network_check.

## R28

The table:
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

The sentence:
> The top driver is Distinct Called Numbers at 27, which raises risk because more distinct numbers may indicate churn intent.

## R29

The table:
```
Predicted churn risk: 85.3% (band: high)
Top features by importance:
1. Status = 2: raises risk
2. Frequency of use = 7: raises risk
3. Age Group = 4: raises risk
Playbook for these features (feature: action id):
- Status: reactivation
- Frequency of use: usage_bundle
- Age Group: account_review
- if none of them raises risk: no_action
Action ids: reactivation = Offer to reactivate an inactive line; usage_bundle = Offer a bundle that fits how the customer calls and texts; account_review = General account review by an agent; no_action = No retention action
```

The sentence:
> The highest-ranked raising feature is Status (2) requiring action 'reactivation'.

## R30

The table:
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

The sentence:
> The top driver raising risk is 'Frequency of use' at 34, which increases churn risk.
