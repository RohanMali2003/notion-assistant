# Active Research Directions

Theoretical and experimental research areas underpinning future iterations of Ocean.

---

## 1. Counterfactual Regret Minimization (CFR) in Personal Decision Trees

### Research Question
*How can algorithmic game theory and Counterfactual Regret Minimization (CFR) be applied to stochastic personal career decisions with imperfect information and asymmetric payoffs?*

### Hypothesis
By modeling high-stakes career decisions as extensive-form games against nature and market forces, we can compute an optimal information-gathering strategy that minimizes worst-case career regret while maximizing exposure to positive black swans.

---

## 2. Multi-Hop Heterogeneous Knowledge Graph Reasoning

### Research Question
*Can recursive SQL CTEs combined with small embedding models perform zero-shot causal attribution across heterogeneous personal databases (finances, tasks, academic papers, contacts)?*

### Implementation Approach
Constructing a unified schema graph where transactions, code reviews, and meetings are typed nodes connected by causal edges (`CAUSED_BY`, `LED_TO`, `BLOCKED_BY`). Multi-hop traversal allows Ocean to answer queries like: *"Which specific research conversations in September directly contributed to the SOSP paper acceptance in February?"*

---

## 3. Algorithmic Cognitive Bias Correction

### Research Question
*How can an AI operating system mathematically model and correct an operator's individual cognitive biases (e.g. Planning Fallacy, Sunk Cost Fallacy, Procrastination via Compliance)?*

### Mathematical Formulation
Track operator-specific prediction variance:

$$\text{Bias}(\theta) = \frac{1}{N}\sum_{i=1}^N (T_{\text{actual}, i} - T_{\text{predicted}, i})$$

When predicting future milestone completion dates, the forecaster automatically applies the empirical bias correction factor $\hat{T} = T_{\text{predicted}} \times (1 + \text{Bias}(\theta))$.
