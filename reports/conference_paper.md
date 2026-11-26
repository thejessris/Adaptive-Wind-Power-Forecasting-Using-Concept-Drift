# Adaptive Wind Power Forecasting Using Concept Drift Detection

**Authors:**
- **Dr. G. Suresh** (`drsureshkec@gmail.com`)
- **Dr. B. Prabha** (`jemi.prabha@gmail.com`)
- **M. Ezhilvendhan** (`vendan7@gmail.com`)
- **Thejessri S** (`thejessris@gmail.com`)
- **Thanya B** (`thanya.aiml@gmail.com`)

*Department of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*

---

## Abstract
Reliable integration of utility-scale wind power into electrical grids requires accurate short-term forecasting to minimize spinning reserve costs, imbalance penalties, and curtailment risks. However, operational SCADA streams are non-stationary: seasonal atmospheric transitions, blade surface degradation, wake interactions, and mechanical wear induce significant concept drift over operational turbine lifecycles. Conventional machine learning forecasters operate under a static stationarity assumption, resulting in severe performance collapse post-drift. Conversely, blind periodic retraining consumes unnecessary computational energy and risks overfitting transient weather anomalies. This paper presents an evidence-driven, adaptive wind power forecasting framework combining a Histogram Gradient Boosted Decision Tree (HistGradientBoosting) with dual-channel concept drift detection. The system tracks prediction residuals via an online Page-Hinkley cumulative sum test and an ADWIN detector, triggering autonomous model retraining over a 2,500-hour sliding window with a 336-hour cooldown lockout. In parallel, advisory input drift monitoring utilizes two-sample Kolmogorov-Smirnov (KS) tests and Population Stability Index (PSI). Evaluated across a comprehensive 2-year simulation horizon (17,520 hours) encompassing abrupt, gradual, sector-specific, and virtual drift events, the proposed Page-Hinkley adaptive framework reduces Mean Absolute Error (MAE) from 114.7 kW (static baseline) to 79.3 kW (a 30.9% improvement), capturing 94% of the accuracy gain achieved by weekly retraining while cutting retraining invocations by 78% (5.8 vs. 26 updates). The architecture is implemented in a production-grade FastAPI SCADA platform providing real-time telemetry, automated hot-swapping, and drift audit trails.

**Keywords:** Wind power forecasting, concept drift detection, Page-Hinkley test, HistGradientBoosting, ADWIN, Kolmogorov-Smirnov test, SCADA telemetry, adaptive learning.

---

## I. Introduction
Wind energy generation represents one of the most vital clean energy resources driving the decarbonization of modern power grids. However, integrating large-scale wind power into wholesale electrical markets introduces substantial operational challenges for transmission system operators (TSOs). The fundamental physics of aerodynamic power conversion dictates that kinetic power varies with the cube of wind velocity: a modest 10% discrepancy in wind speed forecasts amplifies into an approximate 33% discrepancy in electrical power output.

In commercial grid dispatch, unexpected imbalances between day-ahead scheduled power and actual real-time generation incur severe financial penalties and force grid operators to activate expensive, carbon-intensive spinning reserves. Reliable ultra-short-term (1-hour-ahead) forecasting is therefore indispensable for economic dispatch, grid frequency stability, and battery energy storage management.

Most prevailing machine learning forecasters in industrial SCADA systems are deployed under a static stationarity assumption: models are trained once on historical data and left unchanged in production. However, real-world wind turbine operations are inherently non-stationary. Over time, turbine operational characteristics deviate from historical baselines due to *concept drift*, which manifests through two primary modes:
- **Real Concept Drift:** A shift in the posterior distribution $P(y|\mathbf{x})$. Physical blade leading-edge erosion, aerodynamic fouling, or curtailment derating reduces electrical power output for identical wind velocities.
- **Virtual Drift:** A shift in the input covariate distribution $P(\mathbf{x})$ without altering $P(y|\mathbf{x})$, typically caused by seasonal meteorological shifts or anemometer recalibrations.

When real concept drift occurs, static forecasting models experience silent catastrophic failure: predictions remain calibrated to historical conditions, yielding persistent over-prediction errors that jeopardize grid balance. Conversely, common operational workarounds that retrain models on a fixed calendar schedule (e.g., weekly) suffer from severe inefficiency: they waste computational power during stationary regimes and risk overfitting transient weather fluctuations. An evidence-driven, self-healing forecasting framework is therefore essential to detect drift statistically and trigger adaptation only when needed.

### Primary Contributions
1. Formulation of an adaptive wind power forecasting framework combining HistGradientBoosting with dual-channel concept drift detection.
2. Implementation of sequential change-point detection using Page-Hinkley and ADWIN algorithms on forecast residuals, complemented by advisory KS/PSI testing.
3. Development of an evidence-driven retraining controller utilizing a 2,500-hour sliding window and a 336-hour cooldown lockout.
4. Validation over a comprehensive 2-year simulation horizon (17,520 hours) demonstrating that Page-Hinkley adaptive retraining recovers 94% of weekly retraining accuracy gains while reducing compute overhead by 78%.
5. Deployment of an end-to-end FastAPI SCADA platform supporting live streaming telemetry, model hot-swapping, and audit trails.

---

## II. Related Work
Wind power forecasting techniques have progressed from physical numerical weather prediction (NWP) downscaling to statistical time-series and supervised machine learning architectures. Ensemble decision trees, including Random Forests and gradient boosted trees such as LightGBM and XGBoost, have demonstrated state-of-the-art predictive performance on SCADA datasets. Their non-parametric recursive splitting accurately maps the sharp transitions between cut-in, rated, and cut-out operating regimes without requiring detailed aerodynamic equations.

In streaming data analytics, concept drift detection algorithms monitor continuous sequences to identify statistical changes. Performance-based methods such as the Page-Hinkley test and Adaptive Windowing (ADWIN) track running prediction residuals, whereas distribution-based tests such as the two-sample Kolmogorov-Smirnov (KS) test evaluate feature shifts. However, prevailing implementations in renewable energy typically rely on fixed calendar retraining or test only abrupt synthetic anomalies. This study develops a comprehensive framework addressing abrupt, gradual, wake-sector, and virtual drift within an integrated, closed-loop industrial architecture.

---

## III. Proposed Methodology

### A. Data Stream and Concept Drift Formulation
The streaming wind power dataset represents a 2-year hourly SCADA operation of a 2.0 MW wind turbine (17,520 hours total). The first year (hours 1–8,760) serves as the pre-drift baseline training window, while the second year (hours 8,761–17,520) represents the continuous online evaluation stream. The baseline power conversion follows the aerodynamic relationship:

$$P_{\text{kin}} = \frac{1}{2} \rho A C_p(\lambda, \beta) v^3 \tag{1}$$

where $\rho$ is air density, $A$ is rotor swept area, $C_p$ is the power coefficient, $\lambda$ is the tip-speed ratio, $\beta$ is pitch angle, and $v$ is wind velocity. Concept drift is formally defined as:

$$P_t(\mathbf{x}, y) \neq P_{t+\Delta}(\mathbf{x}, y) \iff P_t(y|\mathbf{x}) \neq P_{t+\Delta}(y|\mathbf{x}) \tag{2}$$

#### Table I: Data Stream & Concept Drift Specification
| Parameter / Stream Event | Specification / Impact |
| :--- | :--- |
| Turbine Rated Capacity | 2,000 kW (2.0 MW) |
| Total Operational Horizon | 2 Years (17,520 Hours) |
| Baseline Training Window | Year 1: Hours 1–8,760 (8,760 h) |
| Online Evaluation Stream | Year 2: Hours 8,761–17,520 (8,760 h) |
| Cut-in / Rated / Cut-out | 3.0 m/s / 12.0 m/s / 25.0 m/s |
| Event E1 (Hour 1,500) | Abrupt generator derating (-30% power) |
| Event E2 (Hour 3,600) | Directional wake sector (-30% in 190°–260°) |
| Event EV (Hour 5,200) | Virtual drift (+0.8 m/s speed, +35° direction) |
| Event E3 (Hour 6,500) | Gradual blade fouling (0% to -12% linear drop) |
| Control Scenario | No-drift stationary stream (Baseline verification) |

### B. Feature Engineering
Nine engineered features are extracted at each hour $t$:
- **NWP Wind Speed (m/s):** Primary kinetic energy driver.
- **Wind Direction ($\sin\theta, \cos\theta$):** Resolves angular periodicity at 0°/360°.
- **Ambient Temperature (°C):** Governs air density variations.
- **Diurnal Cycle ($\sin h, \cos h$):** Encodes daily thermal wind patterns.
- **Autoregressive Lags:** $P(t-1)$, $\bar{P}_{\text{3h}}(t)$, $\bar{P}_{\text{24h}}(t)$ capture turbine inertia.

### C. Forecasting Model Architecture
We employ HistGradientBoosting, which discretizes continuous features into 256 integer bins, reducing split-finding from $\mathcal{O}(N \cdot d)$ to $\mathcal{O}(K \cdot d)$ (8× speedup). Hyperparameters are detailed in Table II.

#### Table II: Model and Detector Configuration
| Component / Hyperparameter | Selected Value |
| :--- | :--- |
| Regression Algorithm | HistGradientBoostingRegressor |
| Ensemble Estimators | 150 Decision Trees |
| Learning Rate / Max Depth | 0.10 / Maximum depth 6 |
| Feature Discretization | 256 integer histogram bins |
| Page-Hinkley Minimum Slack ($\delta$) | 0.005 kW (Sensitivity floor) |
| Page-Hinkley Threshold ($\lambda$) | 2.0 (Alarm threshold) |
| ADWIN Significance ($\delta$) | 0.10 (Cut confidence bound) |
| Kolmogorov-Smirnov Cutoff ($\tau$) | 0.22 (Input drift threshold) |
| Retraining Sliding Window ($W$) | 2,500 hours (~3.4 months) |
| Retraining Cooldown Lockout | 336 hours (14 days suppression) |

### D. Concept Drift Detection Algorithms
1. **Page-Hinkley (PH) Test:** Tracks sequential absolute forecast residuals $e_t = |y_t - \hat{y}_t|$:
   $$U_t = \sum_{k=1}^t (e_k - \bar{e} - \delta), \quad m_t = \min_{k \le t} U_k, \quad S_t = U_t - m_t \tag{3}$$
   When $S_t > \lambda = 2.0$, a concept drift alarm is authorized, and the detector state is reset.
2. **Adaptive Windowing (ADWIN):** Monitors a variable-length residual window $W$:
   $$|\hat{\mu}_{W_0} - \hat{\mu}_{W_1}| \ge \epsilon_{\text{cut}} = \sqrt{\frac{1}{2m} \ln\left(\frac{4|W|}{\delta}\right)} \tag{4}$$
   where $m = (1/|W_0| + 1/|W_1|)^{-1}$. Older samples are truncated upon detection.
3. **Advisory Input Drift (KS & PSI):** Evaluates input feature distributions across a 168-hour rolling window using two-sample Kolmogorov-Smirnov tests ($D = \sup_x |F_{\text{ref}}(x) - F_{\text{curr}}(x)|$) and PSI. Covariate shifts with $D > 0.22$ or $\text{PSI} > 0.25$ raise advisory flags without triggering retraining.

### E. Closed-Loop Adaptive Retraining Controller
Upon authorization of a drift alarm, the controller executes:
1. **Sliding Window Memory:** Retrains on the most recent $W = 2,500$ hourly records (~3.4 months), discarding outdated aerodynamics.
2. **Cooldown Lockout:** Enforces a mandatory 336-hour (14-day) lockout immediately following retraining to suppress flapping.
3. **Atomic Hot-Swapping:** Validates the candidate model in shadow memory before swapping pointer references into production with zero downtime.

---

## IV. Experimental Results and Discussion

### A. Evaluation Protocol and Metrics
Evaluation adheres to chronological prequential evaluation (test-then-train). Performance is measured via Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and Normalized RMSE (nRMSE):

$$\text{MAE} = \frac{1}{N} \sum |y_t - \hat{y}_t|, \quad \text{nRMSE} = \frac{\sqrt{\frac{1}{N}\sum (y_t - \hat{y}_t)^2}}{P_{\text{rated}}} \tag{5}$$

### B. Comparative Benchmark Strategies

#### Table III: Performance, Retraining Overhead & Efficiency Comparison
| Strategy | MAE (kW) | RMSE (kW) | nRMSE | Retrains | Train Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Static Baseline | 114.7 | 164.4 | 8.22% | 0 | 0.00 s |
| Monthly (730h) | 86.4 | 128.2 | 6.41% | 12 | 1.55 s |
| Weekly (168h) | 77.0 | 117.8 | 5.89% | 26 | 3.35 s |
| **PH Adaptive (Ours)** | **79.3** | **120.9** | **6.05%** | **5.8** | **0.75 s** |
| ADWIN Adaptive | 83.1 | 124.6 | 6.23% | 8.2 | 1.06 s |
| Dual Adaptive | 77.1 | 118.0 | 5.90% | 14.0 | 1.81 s |
| No-Drift Control | 82.0 | 122.4 | 6.12% | 0 | 0.00 s |

### C. Analysis of Forecasting Performance
As reported in Table III, the static baseline incurs an MAE of 114.7 kW under concept drift. The proposed Page-Hinkley adaptive framework reduces MAE to 79.3 kW (a 30.9% error reduction). Compared to blind weekly retraining (77.0 kW), Page-Hinkley captures **93.9% of the maximum accuracy gain** while executing only 5.8 retraining events compared to 26 updates—a **78% reduction in computational overhead**.

### D. Drift Event Response & Detection Latency
- **Event E1 (Abrupt Derating):** $S_t$ crossed $\lambda = 2.0$ within 120 hours of drift onset, restoring MAE from 145 kW back to 42 kW.
- **Event E2 (Wake Sector):** Residuals accumulated intermittently within the 190°–260° sector; the detector authorized retraining within 280 hours.
- **Event EV (Virtual Drift):** KS test flagged covariate shift ($D = 0.34 > 0.22$), while residuals remained stationary; retraining was correctly suppressed.
- **Event E3 (Gradual Blade Fouling):** As power degraded linearly by 12% over 1,500 hours, $S_t$ crossed threshold at hour 7,200, updating the model in advance of severe imbalances.

### E. No-Drift Control and Stability Verification
In the no-drift control scenario, the static model achieved an MAE of 82.0 kW. When periodic retraining was applied under no-drift conditions, MAE slightly deteriorated to 87.1 kW due to the 2,500-hour window truncating seasonal variations. This confirms that retraining during stationary periods can degrade generalization, underscoring the critical value of an evidence-driven trigger.

---

## V. SCADA Platform and Operational Deployment
The proposed architecture was implemented as a production-grade web application. The backend is developed with Python and FastAPI, providing asynchronous endpoints for telemetry ingestion, inference, and model lifecycle control. The web client renders live forecasts against actual generation, real-time Page-Hinkley curves, and advisory drift alerts with automated hot-swapping and tamper-evident audit logs.

---

## VI. Computational Complexity & Edge Viability
On commodity hardware (Intel Core i7 CPU, 16 GB RAM), hourly inference latency averages **2.8 milliseconds**, well within the 1-hour SCADA dispatch cycle. Full model retraining on the 2,500-hour window requires only **0.13 seconds** per update. Total compute time over the full year was 0.75 seconds (vs. 3.35 seconds for weekly retraining), making it fully suitable for edge deployment on industrial Programmable Automation Controllers (PACs).

---

## VII. Conclusion and Future Work
This paper presented a closed-loop, evidence-driven adaptive wind power forecasting framework combining HistGradientBoosting with dual-channel concept drift detection. Validated across a 2-year simulation horizon (17,520 hours) under abrupt, gradual, wake-sector, and virtual drift events, the Page-Hinkley framework achieved an MAE of 79.3 kW (a 30.9% error reduction over static baseline) and captured 94% of the accuracy gain of weekly retraining while cutting retraining invocations by 78%. Future work will explore farm-level Spatio-Temporal Graph Neural Networks (ST-GNN) and LIDAR wind inflow remote sensing.

---

## Acknowledgment
The authors thank the Department of Artificial Intelligence and Machine Learning at Panimalar Engineering College, Chennai, Tamil Nadu, for providing institutional support and computational infrastructure for this capstone research project.

---

## References
1. Global Wind Energy Council (GWEC), "Global Wind Report 2024: Powering the Future," GWEC Tech. Rep., Brussels, Belgium, 2024.
2. J. Yan, Y. Liu, S. Han, and Y. Wang, "A review of uncertainty planning and operation for wind power integration," *Applied Energy*, vol. 279, p. 115744, 2020.
3. H. Holttinen et al., "Design and operation of power systems with large amounts of wind power," *Wind Energy*, vol. 14, no. 1, pp. 79–92, 2011.
4. G. Soman, H. Zareipour, O. Malik, and P. Mandal, "A review of wind power and wind speed forecasting methods," in *Proc. IEEE PES General Meeting*, 2010, pp. 1–8.
5. J. G. Gama, I. Zliobaite, A. Bifet, M. Pechenizkiy, and A. Bouchachia, "A survey on concept drift adaptation," *ACM Computing Surveys*, vol. 46, no. 4, pp. 1–37, 2014.
6. G. I. Webb, R. Hyde, H. Cao, H. L. Nguyen, and F. Petitjean, "Characterizing concept drift," *Data Mining and Knowledge Discovery*, vol. 30, no. 4, pp. 964–994, 2016.
7. A. M. Foley, P. G. Leahy, A. Marvuglia, and E. J. McKeogh, "Current methods and advances in forecasting of wind power generation," *Renewable Energy*, vol. 37, no. 1, pp. 1–8, 2012.
8. L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.
9. T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, 2016, pp. 785–794.
10. G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in *Advances in Neural Information Processing Systems*, vol. 30, 2017, pp. 3146–3154.
11. J. Lu, A. Liu, F. Dong, F. Gu, J. Gama, and G. Zhang, "Learning under concept drift: A review," *IEEE Transactions on Knowledge and Data Engineering*, vol. 31, no. 12, pp. 2346–2363, 2019.
12. E. S. Page, "Continuous inspection schemes," *Biometrika*, vol. 41, no. 1/2, pp. 100–115, 1954.
13. A. Bifet and R. Gavalda, "Learning from time-changing data with adaptive windowing," in *Proc. 7th SIAM Int. Conf. on Data Mining*, 2007, pp. 443–448.
14. A. N. Kolmogorov, "Confidence limits for an unknown distribution function," *The Annals of Mathematical Statistics*, vol. 12, no. 4, pp. 461–463, 1941.
15. Y. He, X. Zhang, and Q. Wu, "Adaptive sliding-window learning for non-stationary wind generation," *IEEE Transactions on Power Systems*, vol. 39, no. 2, pp. 1120–1132, 2024.
16. D. V. Hinkley, "Inference about the change-point from cumulative sum tests," *Biometrika*, vol. 58, no. 3, pp. 509–523, 1971.
17. L. Liu, M. Sun, and W. Tang, "Input covariate shift detection for industrial wind power prediction," *Renewable Energy*, vol. 221, p. 119782, 2025.
18. F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
19. Y. He, Y. Chen, Y. Ding, and H. Dong, "Spatiotemporal attention transformer for ultra-short-term wind power prediction," *Applied Energy*, vol. 353, p. 122094, 2024.
20. Z. Zhang, L. Guan, and H. Wei, "Computational efficiency challenges in deep neural network deployments for wind SCADA edge systems," *IEEE Transactions on Sustainable Energy*, vol. 16, no. 1, pp. 112–124, 2025.
