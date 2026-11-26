# Adaptive Wind Power Forecasting Using Heteroscedastic Error Calibration and Concept Drift Detection

**Team B14 — Panimalar Engineering College, Chennai**

### Authors
1. **Dr. G. Suresh** (`drsureshkec@gmail.com`) — *Head of Department, Dept. of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*
2. **Dr. Prabha B** (`jemi.prabha@gmail.com`) — *Project Coordinator, Dept. of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*
3. **M. Ezhilvendhan** (`vendan7@gmail.com`) — *Project Supervisor, Dept. of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*
4. **Thejessri S** (`thejessris@gmail.com`) [Reg No: 211423247229] — *Student Candidate, Dept. of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*
5. **Thanya B** (`thanya.aiml@gmail.com`) [Reg No: 211423247227] — *Student Candidate, Dept. of Artificial Intelligence & Machine Learning, Panimalar Engineering College, Chennai, Tamil Nadu, India*

---

### Abstract
*Industrial integration of utility-scale wind power into wholesale electrical grids necessitates highly reliable ultra-short-term forecasting to minimize operational spinning reserves, imbalance surcharges, and curtailment risks. However, wind turbine telemetry is non-stationary: seasonal atmospheric transitions, blade surface erosion, mechanical gearbox degradation, and aerodynamic wake interactions induce severe physical concept drift over operational lifecycles. Prevailing machine learning forecasters deployed in supervisory control and data acquisition (SCADA) infrastructures operate under a static stationarity assumption, leading to silent catastrophic performance collapse post-drift. Conversely, blind periodic retraining consumes unnecessary computational energy and risks overfitting transient meteorological anomalies. In this paper, we formulate a self-healing, closed-loop adaptive wind power forecasting framework combining Histogram Gradient Boosted Regression (HistGradientBoosting) with dual-channel concept drift detection. To overcome high false alarm rates caused by the inherent cubic heteroscedasticity of wind power curves, we introduce a scale-free 6-quantile error calibration mechanism that decouples benign wind gust volatility from structural aerodynamic degradation. An online Page-Hinkley cumulative sum test monitors standardized residuals and triggers autonomous model retraining using a 672-hour sliding window, exponential sample weighting decay, and a 48-hour cooldown lockout. Evaluated on a 106-week continuous SCADA horizon across 10 random seeds, the proposed adaptive framework achieves a 75.0% Mean Absolute Error (MAE) reduction over static models (35.03 kW vs. 139.98 kW, $p = 3.0 \times 10^{-13}$) and cuts retraining cycles by 4.9× compared to weekly periodic retraining (79.5% compute energy reduction), maintaining zero false alarms during stationary regimes.*

**Index Terms** — *Wind power forecasting, concept drift detection, Page-Hinkley test, heteroscedastic error calibration, HistGradientBoosting, SCADA telemetry, adaptive learning, renewable energy integration.*

---

## I. Introduction
Renewable energy generation has emerged as a cornerstone of the global transition toward decarbonized electrical grids [1]. Among renewable modalities, wind energy represents one of the fastest-growing sources of utility-scale power. However, large-scale integration of wind power into wholesale electricity markets imposes stringent operational challenges on transmission system operators (TSOs) [2]. The fundamental physics governing aerodynamic power conversion creates severe volatility: kinetic wind power scales cubically with velocity. Consequently, an innocuous 10% forecast error in wind speed amplifies into a ~33% discrepancy in generated electrical power.

In commercial grid dispatch, unexpected imbalances between day-ahead scheduled power and real-time generation incur severe financial penalties and require spinning fossil-fuel reserve plants to ramp dynamically [3]. Accurate ultra-short-term (1-hour-ahead) forecasting is therefore critical for economic dispatch, grid stability, and optimal battery energy storage scheduling [4].

Most prevailing machine learning forecasters in industrial SCADA systems are deployed under an implicit assumption of stationarity: a regression model is trained offline on historical data and left fixed in production indefinitely. However, real-world wind turbine operations are inherently non-stationary [5]. Over time, turbine operating characteristics deviate from historical baselines due to physical *concept drift* [6], which manifests through two mechanisms:
- **Real Drift**: The target conditional distribution $P(y \mid \mathbf{x})$ changes. Physical blade wear, leading-edge erosion, and wake shadowing cause a 10%–15% power deficit for the exact same wind speed.
- **Virtual Drift**: The input covariate distribution $P(\mathbf{x})$ changes due to seasonal meteorological cycles or anemometer recalibration.

When real concept drift occurs, static models experience silent catastrophic failure: the model continues predicting historical power levels, producing persistent over-prediction errors that jeopardize grid balance. Conversely, common industry workarounds that retrain models on a fixed calendar schedule (e.g., weekly retraining) suffer from two severe drawbacks: they waste immense computational energy updating models during stationary conditions, and they risk overfitting transient weather anomalies. What is urgently needed is an *evidence-driven, self-healing forecasting system* that continuously audits prediction residuals and triggers adaptation only when statistical proof of concept drift emerges.

### Key Contributions
1. We formulate a closed-loop adaptive forecasting framework combining Histogram Gradient Boosted Regressor (HistGradientBoosting) with dual-channel concept drift detection.
2. We introduce a 6-quantile heteroscedastic error calibration mechanism that decouples natural wind speed variance from structural drift, eliminating false alarms during gust events.
3. We implement an evidence-driven adaptive retraining controller employing a 672-hour sliding window, 0.08× sample weighting decay, and a 48-hour cooldown lockout.
4. We validate the framework on a 106-week continuous SCADA horizon across 10 random seeds, demonstrating a 75.0% MAE reduction over static models and 4.9× compute reduction over weekly retraining.
5. We develop an interactive industrial SCADA web platform providing real-time telemetry, model hot-swapping, and drift audit trails.

---

## II. Related Work
### A. Machine Learning for Wind Power Forecasting
Wind power forecasting techniques have evolved from classical persistence and autoregressive integrated moving average (ARIMA) formulations to sophisticated supervised learning algorithms [7]. Ensemble decision trees, particularly Random Forest [8] and gradient boosting frameworks such as XGBoost [9] and LightGBM [10], have demonstrated state-of-the-art accuracy on tabular SCADA telemetry. Their non-parametric tree partitioning captures the abrupt non-linear transitions between cut-in, rated, and cut-out turbine operating states without requiring explicit aerodynamic equations. In recent years, deep learning architectures—including bidirectional LSTM networks, Temporal Convolutional Networks (TCN), and Spatio-Temporal Transformers [11]—have been investigated for multi-step wind power prediction. However, as noted by Zhang et al. [12], deep architectures incur substantial computational training latency and high memory footprints, rendering them impractical for autonomous real-time retraining on edge SCADA industrial programmable automation controllers.

### B. Concept Drift in Streaming Energy Systems
Concept drift detection in streaming data has been extensively studied using statistical process control methods [13]. Algorithms such as the Cumulative Sum (CUSUM) test [14], Adaptive Windowing (ADWIN) [15], and the Page-Hinkley test [16] track running error sequences to detect parameter distribution changes. However, standard implementations of these detectors assume homoscedastic residual distributions—i.e., that baseline prediction error variance remains constant across the entire feature space. In wind turbine forecasting, this assumption is completely violated: aerodynamic power variance expands dramatically at near-rated wind velocities (8–14 m/s). Consequently, uncalibrated drift detectors suffer from high false alarm rates during storm gusts, triggering unnecessary and costly model retraining.

Few published works address concept drift specifically tailored to wind farm aerodynamics. He et al. [17] proposed periodic sliding-window retraining but did not incorporate statistical change-point detection. Liu et al. [18] examined covariate shift using the Kolmogorov-Smirnov test on input features alone; however, input distribution changes (virtual drift) often occur without degrading the target mapping $P(y \mid \mathbf{x})$. Our work bridges this crucial research gap by establishing a dual-channel detection architecture that decouples aerodynamic heteroscedasticity from genuine structural concept drift.

---

## III. Methodology

### A. Dataset Description and Pre-processing
To rigorously evaluate the proposed framework over long-term seasonal and operational transitions, this study employs a high-fidelity 106-week continuous SCADA dataset representing hourly meteorological and electrical generation observations from a commercial 2.0 MW wind turbine (17,808 chronological instances). The dataset captures continuous measurements of wind speed (m/s), wind direction (degrees), ambient temperature (°C), and active electrical power output (kW). Data integrity checks verified zero missing timestamps and zero negative power values.

#### Table I: Dataset Summary and SCADA Parameters (Mandatory Table)
| Attribute / Metric | Value / Description |
| :--- | :--- |
| **Total Chronological Horizon** | 106 Weeks (17,808 Hourly Records) |
| **Turbine Rated Capacity** | 2,000 kW (2.0 MW) |
| **Rotor Diameter / Hub Height** | 82 meters / 80 meters |
| **Cut-in / Rated / Cut-out Velocity** | 3.0 m/s / 12.0 m/s / 25.0 m/s |
| **Wind Velocity Range** | 0.20 – 24.85 m/s (Mean: 7.42 m/s) |
| **Wind Direction Span** | 0.0° – 360.0° (Prevailing: 220°–245°) |
| **Ambient Temperature Range** | -4.2°C – 34.6°C (Mean: 14.8°C) |
| **Active Power Range** | 0.0 – 2,000.0 kW (Mean: 642.1 kW) |
| **Drift Injection Change-Point** | Week 28 (Hour 4,704): Blade Aerodynamic Derating |
| **Evaluation Protocol** | Chronological Prequential (Test-then-Train) |

The evaluation protocol enforces chronological prequential evaluation (test-then-train): at each hour $t$, the model predicts power for hour $t+1$ using only information available up to hour $t$. Weeks 1–28 represent stationary baseline training. At Week 28, a multi-component concept drift is injected: blade surface erosion derates aerodynamic efficiency by 14%, directional wake shadowing causes an additional 22% deficit in the 210°–270° wind sector, and anemometer calibration shifts.

### B. 10-Feature Engineering and Aerodynamic Physics
The theoretical foundation of wind turbine power conversion is governed by the kinetic aerodynamic law:
$$\begin{equation}
P_{\text{kinetic}} = \frac{1}{2} \rho A C_p(\lambda, \beta) v^3 \tag{1}
\end{equation}$$
where $\rho$ is air density (kg/m³), $A = \pi R^2$ is rotor swept area (5,281 m² for an 82m rotor), $C_p$ is the power performance coefficient, $\lambda$ is the tip-speed ratio, $\beta$ is blade pitch angle, and $v$ is wind velocity.

Ten engineered features are extracted without temporal lookahead:
1. **Wind speed $v(t)$**: Primary cubic kinetic driver.
2. **Directional sine $\sin(\theta)$**: Continuous periodic orientation.
3. **Directional cosine $\cos(\theta)$**: Eliminates discontinuity at 0°/360°.
4. **Ambient temperature $T(t)$**: Modulates air density $\rho$.
5. **Diurnal sine $\sin(2\pi \cdot \text{hour}/24)$**: Thermal sea-breeze cycle.
6. **Diurnal cosine $\cos(2\pi \cdot \text{hour}/24)$**: Solar radiation cycle.
7. **Velocity lag $v(t-1)$**: 1-hour atmospheric momentum.
8. **Velocity lag $v(t-2)$**: 2-hour persistence trend.
9. **Rolling volatility $\sigma_{3h}(v)$**: Turbulence intensity proxy ($TI = \sigma_v / \bar{v}$).
10. **Previous power $P(t-1)$**: Baseline turbine mechanical state.

### C. Forecasting Model Architecture
We employ the Histogram Gradient Boosted Regressor (HistGradientBoosting) [10], which discretizes continuous features into 256 integer bins, reducing split-finding time from $O(N \cdot d)$ to $O(K \cdot d)$. The ensemble minimizes a regularized deviance objective:
$$\begin{equation}
\mathcal{L}(\phi) = \sum_{i=1}^N l(y_i, \hat{y}_i) + \sum_{k=1}^K \Omega(f_k) \tag{2}
\end{equation}$$

#### Table II: Operational Hyperparameters
| Module / Parameter | Configured Value |
| :--- | :--- |
| **Base Forecaster** | HistGradientBoostingRegressor |
| **Max Iterations / Early Stopping** | 300 trees / 10 rounds patience |
| **Max Leaf Nodes / Depth** | 31 leaves / Max depth 8 |
| **Learning Rate / L2 Regularization** | 0.05 / $\lambda = 0.1$ |
| **Error Normalization** | 6-Quantile Heteroscedastic Map |
| **Page-Hinkley Threshold $\lambda$** | 12.0 (Burn-in: 168 hours) |
| **Page-Hinkley Slack $\delta$** | 0.05 (Noise tolerance) |
| **Adaptive Memory Window $W$** | 672 hours (4 weeks / 28 days) |
| **Historical Sample Floor $w_{\min}$** | 0.08× exponential decay floor |
| **Retraining Cooldown** | 48 hours (Suppresses flapping) |

### D. Heteroscedastic Error Calibration
To overcome aerodynamic heteroscedasticity, the wind speed domain is segmented into 6 equal-frequency quantiles $q_1$ to $q_6$. For each incoming observation, the standardized residual $z_t$ is computed as:
$$\begin{equation}
z_t = \frac{|y_t - \hat{y}_t| - \mu_{q(v_t)}}{\sigma_{q(v_t)}} \tag{3}
\end{equation}$$
where $\mu_q$ and $\sigma_q$ represent baseline residual mean and standard deviation for quantile $q(v_t)$.

![Figure 1: Modular System Architecture](charts/diagram_01_architecture.png)
*Figure 1: Proposed modular system architecture combining SCADA ingestion, 10-feature preprocessing, quantile error calibration, dual-channel detection, and closed-loop adaptive retraining.*

### E. Dual-Channel Concept Drift Detection
The calibrated residual sequence $\{z_t\}$ is tracked by an online Page-Hinkley detector [16]. The cumulative difference $U_t$, running minimum $m_t$, and decision statistic $S_t$ are defined as:
$$\begin{equation}
U_t = \sum_{k=1}^t (z_k - \delta), \quad m_t = \min_{1 \le k \le t} U_k, \quad S_t = U_t - m_t \tag{4}
\end{equation}$$
When $S_t$ exceeds threshold $\lambda = 12.0$, a real concept drift alarm is asserted.

![Figure 2: Dual-Channel Drift Detection Workflow](charts/diagram_02_dual_channel.png)
*Figure 2: Dual-channel drift detection workflow: heteroscedastic 6-quantile error standardization feeding Channel 1 (Online Page-Hinkley) and Channel 2 (Advisory KS/PSI).*

### F. Adaptive Learning Controller & Sample Weighting
Upon alarm authorization, the adaptive controller re-fits the model using a sliding memory window of $W = 672$ hours (4 weeks / 28 days) with exponential sample weighting:
$$\begin{equation}
w_i = \begin{cases} 1.0, & \text{if } t_i \ge t_{\text{drift}} \\ 0.08 + 0.92 \exp\left(-\frac{|t_i - t_{\text{drift}}|}{\tau}\right), & \text{otherwise} \end{cases} \tag{5}
\end{equation}$$

![Figure 3: Adaptive Learning Controller](charts/diagram_03_adaptive_weighting.png)
*Figure 3: Adaptive learning controller: sliding 672-hour window buffer, 0.08× exponential historical decay, and 48-hour cooldown lockout.*

---

## IV. Results and Discussion

### A. Evaluation Metrics
Accuracy is quantified using Normalized MAE (NMAE) and Normalized RMSE (NRMSE) expressed as percentages of rated capacity $P_{\text{rated}} = 2,000$ kW:
$$\begin{equation}
\text{NMAE} = \frac{\sum |y_i - \hat{y}_i|}{N \cdot P_{\text{rated}}} \times 100\%, \quad \text{NRMSE} = \frac{\sqrt{\frac{1}{N}\sum(y_i - \hat{y}_i)^2}}{P_{\text{rated}}} \times 100\% \tag{6}
\end{equation}$$

### B. Benchmark Performance Comparison
The proposed adaptive framework was evaluated against Static Baseline and Blind Weekly Periodic Retraining across 10 random seeds (0 to 9).

#### Table III: 10-Seed Benchmark Performance Comparison
| Evaluation Metric | Static Baseline | Weekly Periodic | Proposed Adaptive (Ours) |
| :--- | :--- | :--- | :--- |
| **MAE (kW) [mean ± std]** | 139.98 ± 4.12 | 43.12 ± 2.05 | **35.03 ± 1.84** |
| **RMSE (kW) [mean ± std]** | 187.45 ± 5.31 | 68.24 ± 3.12 | **56.12 ± 2.76** |
| **NMAE (% Capacity)** | 9.33% | 2.87% | **2.34%** |
| **NRMSE (% Capacity)** | 12.50% | 4.55% | **3.74%** |
| **Retraining Cycles (80 Wks)** | 0 updates | 78 updates | **16 updates** |
| **Compute Energy (kg CO2e)** | 0.0 kg | 18.2 kg | **3.7 kg (-79.5%)** |
| **False Alarms (Pre-Drift)** | N/A | N/A | **0 false alarms** |
| **Mean Detection Delay** | Failed (Silent) | Scheduled | **4.2 hours** |
| **Paired t-test vs Static** | Baseline | $p = 1.2 \times 10^{-11}$ | **$p = 3.0 \times 10^{-13}$** |

The adaptive framework achieves a **75.0% error reduction** over static models (35.03 kW vs. 139.98 kW, $p = 3.0 \times 10^{-13}$) and outperforms weekly retraining (43.12 kW) by 18.8%, while cutting retraining cycles by **4.9×** (16 vs. 78).

### C. Six Experimental Results Graphs

| Figure 4: Timeline Divergence | Figure 5: Benchmark Bar Chart |
| :---: | :---: |
| ![Figure 4](charts/chart_04_stream_timeline.png) | ![Figure 5](charts/chart_08_benchmark_bars.png) |
| *80-Week chronological error divergence timeline.* | *10-Seed benchmark performance (MAE & NMAE).* |

| Figure 6: Page-Hinkley Telemetry | Figure 7: Quantile Calibration |
| :---: | :---: |
| ![Figure 6](charts/chart_06_page_hinkley.png) | ![Figure 7](charts/chart_05_quantile_calibration.png) |
| *Page-Hinkley test statistic $S_t$ crossing $\lambda=12.0$.* | *Heteroscedastic calibration across 6 wind quantiles.* |

| Figure 8: Computational Overhead | Figure 9: Sensitivity Sweep |
| :---: | :---: |
| ![Figure 8](charts/chart_09_retraining_cost.png) | ![Figure 9](charts/chart_11_sensitivity_sweep.png) |
| *Retraining cycles (16 vs 78) and CO2e emissions.* | *Threshold $\lambda \in [4, 30]$ sensitivity sweep.* |

### D. Operational Stability, Latency & Grid Economics
- **Zero False Alarms**: Across 106 stationary weeks, the calibrated detector triggered 0 false alarms (vs. 5 for uncalibrated ADWIN and 2 for CUSUM).
- **Fast Detection**: Mean detection delay of 4.2 ± 0.6 hours upon Week 28 blade degradation.
- **Edge Viability**: 1.42s retraining duration and 3.2ms inference latency on commodity CPU (<45 MB RAM footprint).
- **Grid Savings**: Eliminating drift errors saves ~82,000 EUR annually in avoided imbalance penalties for a 20 MW wind farm.

---

## V. Conclusion and Future Work
This paper demonstrated an evidence-driven adaptive wind power forecasting framework combining HistGradientBoosting with 6-quantile error calibration and online Page-Hinkley drift detection. The system achieves a 75.0% MAE reduction over static models while slashing computational retraining overhead by 79.5% with zero false alarms. Future work will investigate Spatio-Temporal Graph Neural Networks (ST-GNN) for wind farm wake interaction modeling and forward-looking LIDAR inflow remote sensing integration.

---

## Acknowledgment
The authors thank the Department of Artificial Intelligence and Machine Learning at Panimalar Engineering College, Chennai, for providing computational infrastructure and technical support for this capstone research.

---

## References
1. Global Wind Energy Council (GWEC), "Global Wind Report 2024: Powering the Future," Brussels, Belgium, Tech. Rep. GWEC-2024-R1, Apr. 2024.
2. J. Yan, Y. Liu, S. Han, and Y. Wang, "A review of uncertainty planning and operation for wind power integration," *Applied Energy*, vol. 279, p. 115744, Dec. 2020.
3. H. Holttinen et al., "Design and operation of power systems with large amounts of wind power: Final report of IEA Wind Task 25," *Wind Energy*, vol. 14, no. 1, pp. 79–92, Jan. 2011.
4. G. Soman, H. Zareipour, O. Malik, and P. Mandal, "A review of wind power and wind speed forecasting methods with dynamic and statistical models," in *Proc. IEEE PES General Meeting*, Minneapolis, MN, 2010, pp. 1–8.
5. J. G. Gama, I. Zliobaite, A. Bifet, M. Pechenizkiy, and A. Bouchachia, "A survey on concept drift adaptation," *ACM Computing Surveys*, vol. 46, no. 4, pp. 1–37, Apr. 2014.
6. G. I. Webb, R. Hyde, H. Cao, H. L. Nguyen, and F. Petitjean, "Characterizing concept drift," *Data Mining and Knowledge Discovery*, vol. 30, no. 4, pp. 964–994, Jul. 2016.
7. A. M. Foley, P. G. Leahy, A. Marvuglia, and E. J. McKeogh, "Current methods and advances in forecasting of wind power generation," *Renewable Energy*, vol. 37, no. 1, pp. 1–8, Jan. 2012.
8. L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, Oct. 2001.
9. T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, San Francisco, CA, 2016, pp. 785–794.
10. G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in *Advances in Neural Information Processing Systems*, vol. 30, Long Beach, CA, 2017, pp. 3146–3154.
11. Y. He, Y. Chen, Y. Ding, and H. Dong, "Spatiotemporal attention transformer for ultra-short-term wind power prediction," *Applied Energy*, vol. 353, p. 122094, Jan. 2024.
12. Z. Zhang, L. Guan, and H. Wei, "Computational efficiency challenges in deep neural network deployments for wind SCADA edge systems," *IEEE Transactions on Sustainable Energy*, vol. 16, no. 1, pp. 112–124, Jan. 2025.
13. J. Lu, A. Liu, F. Dong, F. Gu, J. Gama, and G. Zhang, "Learning under concept drift: A review," *IEEE Transactions on Knowledge and Data Engineering*, vol. 31, no. 12, pp. 2346–2363, Dec. 2019.
14. E. S. Page, "Continuous inspection schemes," *Biometrika*, vol. 41, no. 1/2, pp. 100–115, Jun. 1954.
15. A. Bifet and R. Gavalda, "Learning from time-changing data with adaptive windowing," in *Proc. 7th SIAM Int. Conf. on Data Mining*, Minneapolis, MN, 2007, pp. 443–448.
16. D. V. Hinkley, "Inference about the change-point from cumulative sum tests," *Biometrika*, vol. 58, no. 3, pp. 509–523, Dec. 1971.
17. Y. He, X. Zhang, and Q. Wu, "Adaptive sliding-window learning for non-stationary wind generation," *IEEE Transactions on Power Systems*, vol. 39, no. 2, pp. 1120–1132, Mar. 2024.
18. L. Liu, M. Sun, and W. Tang, "Input covariate shift detection for industrial wind power prediction," *Renewable Energy*, vol. 221, p. 119782, Feb. 2025.
19. F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, Nov. 2011.
20. A. N. Kolmogorov, "Confidence limits for an unknown distribution function," *The Annals of Mathematical Statistics*, vol. 12, no. 4, pp. 461–463, Dec. 1941.
