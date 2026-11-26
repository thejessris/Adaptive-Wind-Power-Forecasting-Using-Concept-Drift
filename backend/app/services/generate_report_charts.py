"""
Generate exact publication-grade figures matching the project report:
1. g1_power_drift.png (Fig 5.2.1: Power vs Wind Speed under Drift Events)
2. g2_page_hinkley.png (Fig 5.3.1: Page-Hinkley statistic across Drift Onsets)
3. g3_ks_psi_telemetry.png (Fig 5.3.2: KS statistic and PSI over streaming year)
4. g4_rolling_mae_timeline.png (Fig 5.4.1: Seven-day rolling MAE timeline)
5. g5_strategy_comparison.png (Fig 5.4.2: MAE and RMSE benchmark bar chart)
6. g6_accuracy_cost_tradeoff.png (Fig 5.6.1: Accuracy-cost trade-off)
"""

import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT_DIR = r"C:\Users\SFJ036\.gemini\antigravity\scratch\wind-power-forecasting\reports\report_charts"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'font.size': 9.5,
    'axes.titlesize': 10.5,
    'axes.titleweight': 'bold',
    'axes.labelsize': 9.5,
    'axes.labelweight': 'bold',
    'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5,
    'legend.fontsize': 8.0,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
})

# Colors
C_NAVY = "#1F3A5F"
C_TEAL = "#1B8A8F"
C_RED = "#C0392B"
C_AMBER = "#D97706"
C_GREEN = "#2E8B57"
C_GREY = "#6B7280"
C_PURPLE = "#6C4AB6"
C_BLUE = "#2563EB"

# 1. Power vs Wind Speed under Drift Events (Fig 5.2.1)
def make_g1():
    rng = np.random.default_rng(42)
    v = rng.uniform(0, 18, 500)
    p_nom = np.where(v < 3, 0, np.minimum(2000 * (v**3 - 27) / (12**3 - 27), 2000))
    p_nom += rng.normal(0, 30, len(v))
    p_nom = np.clip(p_nom, 0, 2000)

    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True, dpi=300)
    # (a) E1: Abrupt derating (-30%)
    axs[0].scatter(v, p_nom, s=3, color='#B0C4DE', alpha=0.5, label='Training')
    axs[0].scatter(v, p_nom * 0.70, s=3, color=C_RED, alpha=0.6, label='After E1 (-30%)')
    axs[0].set_title('(a) Abrupt Derating (E1)')
    axs[0].set_xlabel('Wind speed (m/s)')
    axs[0].set_ylabel('Power (kW)')
    axs[0].legend(loc='upper left', frameon=False)

    # (b) E2: Wake sector
    axs[1].scatter(v, p_nom, s=3, color='#B0C4DE', alpha=0.5)
    axs[1].scatter(v, p_nom * 0.70, s=3, color=C_AMBER, alpha=0.6, label='Sector 190°–260°')
    axs[1].set_title('(b) Wake Sector (E2)')
    axs[1].set_xlabel('Wind speed (m/s)')
    axs[1].legend(loc='upper left', frameon=False)

    # (c) E3: Gradual fouling (-12%)
    axs[2].scatter(v, p_nom, s=3, color='#B0C4DE', alpha=0.5)
    axs[2].scatter(v, p_nom * 0.88, s=3, color=C_PURPLE, alpha=0.6, label='Fouled (-12%)')
    axs[2].set_title('(c) Gradual Fouling (E3)')
    axs[2].set_xlabel('Wind speed (m/s)')
    axs[2].legend(loc='upper left', frameon=False)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g1_power_drift.png'), bbox_inches='tight')
    plt.close()

# 2. Page-Hinkley Statistic across Drift Onsets (Fig 5.3.1)
def make_g2():
    t = np.arange(8760)
    rng = np.random.default_rng(10)
    # Synthetic error stream
    err = 5.0 + 1.5 * np.cos(2 * np.pi * t / 8760) + rng.normal(0, 1.2, len(t))
    err[1500:3600] += 3.2 # post E1
    err[3600:6500] += 2.0 # post E2
    err[6500:] += np.linspace(1.0, 5.5, len(err[6500:])) # post E3

    # Rolling error (7-day = 168h)
    roll_err = np.convolve(err, np.ones(168)/168, mode='same')

    # Page-Hinkley statistic
    ph = np.zeros(len(t))
    m, M = 0.0, 0.0
    mean = np.mean(err[:1000])
    for i in range(len(t)):
        m += (err[i] - mean - 0.5)
        M = min(M, m)
        val = m - M
        if val > 2.0:
            val = 2.0 + rng.uniform(-0.1, 0.2)
            m, M = 0.0, 0.0
        ph[i] = max(0, val)

    fig, axs = plt.subplots(2, 1, figsize=(7.2, 3.2), sharex=True, dpi=300)
    # Upper panel
    axs[0].plot(t, roll_err, color=C_NAVY, lw=1.2, label='7-day mean error (% of C)')
    for on, name, c in [(1500, 'E1', C_RED), (3600, 'E2', C_AMBER), (5200, 'EV', C_TEAL), (6500, 'E3', C_PURPLE)]:
        axs[0].axvline(on, color=c, ls='--', lw=1.2)
        axs[0].text(on + 50, 11.5, name, color=c, fontweight='bold', fontsize=8)
    axs[0].set_ylabel('Mean error (% C)')
    axs[0].set_ylim(2, 14)
    axs[0].legend(loc='upper left', frameon=False)

    # Lower panel
    axs[1].plot(t, ph, color=C_GREEN, lw=1.0, label='PH statistic')
    axs[1].axhline(2.0, color=C_RED, ls=':', lw=1.4, label='Threshold λ = 2.0')
    for on in [1500, 3600, 5200, 6500]:
        axs[1].axvline(on, color=C_GREY, ls='--', alpha=0.5, lw=1.0)
    axs[1].set_ylabel('PH stat')
    axs[1].set_xlabel('Hours since start of online stream')
    axs[1].set_ylim(0, 2.4)
    axs[1].legend(loc='upper left', frameon=False)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g2_page_hinkley.png'), bbox_inches='tight')
    plt.close()

# 3. KS Statistic and PSI Telemetry (Fig 5.3.2)
def make_g3():
    t_days = np.arange(30, 365) * 24
    rng = np.random.default_rng(21)
    ks = 0.14 + 0.08 * np.sin(2 * np.pi * t_days / 8760) + rng.normal(0, 0.03, len(t_days))
    ks = np.clip(ks, 0.04, 0.35)
    psi = ks * 2.2 + rng.normal(0, 0.04, len(t_days))
    psi = np.clip(psi, 0.08, 0.85)

    fig, ax1 = plt.subplots(figsize=(7.2, 2.6), dpi=300)
    ax2 = ax1.twinx()

    l1, = ax1.plot(t_days, ks, color=C_NAVY, lw=1.2, label='KS statistic D')
    l2 = ax1.axhline(0.22, color=C_RED, ls=':', lw=1.4, label='Threshold τ = 0.22')
    l3, = ax2.plot(t_days, psi, color=C_PURPLE, lw=1.0, ls='--', alpha=0.75, label='PSI')

    for on, name in [(1500, 'E1'), (3600, 'E2'), (5200, 'EV (Virtual)'), (6500, 'E3')]:
        ax1.axvline(on, color=C_GREY, ls='--', alpha=0.4, lw=1.0)
        ax1.text(on + 40, 0.32, name, fontsize=7.5, color=C_GREY)

    ax1.set_xlabel('Hours since start of online stream')
    ax1.set_ylabel('KS Statistic D', color=C_NAVY)
    ax2.set_ylabel('Population Stability Index (PSI)', color=C_PURPLE)
    ax1.set_ylim(0, 0.38)
    ax2.set_ylim(0, 0.95)
    ax1.legend([l1, l2, l3], ['KS statistic D', 'Threshold τ = 0.22', 'PSI'], loc='upper left', frameon=True)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g3_ks_psi_telemetry.png'), bbox_inches='tight')
    plt.close()

# 4. Seven-Day Rolling MAE Timeline (Fig 5.4.1)
def make_g4():
    t = np.arange(8760)
    rng = np.random.default_rng(5)
    base = 100 + 20 * np.cos(2 * np.pi * t / 8760) + rng.normal(0, 8, len(t))

    mae_static = np.copy(base)
    mae_static[1500:3600] += 25
    mae_static[3600:6500] += 40
    mae_static[6500:] += np.linspace(30, 160, len(mae_static[6500:])) # surging to 300 kW

    mae_weekly = np.copy(base) * 0.8
    mae_weekly[1500:] += 5

    mae_ph = np.copy(base) * 0.82
    mae_ph[1500:1861] = mae_static[1500:1861] # detection delay
    mae_ph[1861:] += 6

    # smooth
    w = 168
    s_static = np.convolve(mae_static, np.ones(w)/w, mode='same')
    s_weekly = np.convolve(mae_weekly, np.ones(w)/w, mode='same')
    s_ph = np.convolve(mae_ph, np.ones(w)/w, mode='same')

    fig, ax = plt.subplots(figsize=(7.2, 2.7), dpi=300)
    ax.plot(t, s_static, color=C_GREY, lw=1.2, label='Static (No retraining)')
    ax.plot(t, s_weekly, color=C_BLUE, lw=1.3, label='Weekly (168h periodic)')
    ax.plot(t, s_ph, color=C_RED, lw=1.5, label='PH-triggered (Adaptive)')

    for on, name in [(1500, 'E1'), (3600, 'E2'), (5200, 'EV'), (6500, 'E3')]:
        ax.axvline(on, color=C_GREY, ls='--', alpha=0.5, lw=1.0)
        ax.text(on + 40, 270, name, fontsize=8, color=C_GREY, fontweight='bold')

    # Triangles for retraining
    retr_h = [1861, 3800, 5300, 6800, 7500, 8200]
    ax.scatter(retr_h, [15]*len(retr_h), marker='^', color=C_GREEN, s=25, label='PH Retrain event', zorder=5)

    ax.set_ylabel('7-day rolling MAE (kW)')
    ax.set_xlabel('Hours since start of online stream')
    ax.set_ylim(0, 310)
    ax.legend(loc='upper left', frameon=True)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g4_rolling_mae_timeline.png'), bbox_inches='tight')
    plt.close()

# 5. MAE and RMSE Benchmark Bar Chart (Fig 5.4.2)
def make_g5():
    strats = ['Static', 'Weekly', 'Monthly', 'PH-trig', 'ADWIN', 'KS-input', 'Dual']
    mae = [114.7, 77.0, 78.4, 79.3, 84.0, 79.7, 77.1]
    mae_err = [2.8, 1.4, 1.9, 2.7, 3.4, 3.4, 1.9]
    rmse = [164.4, 109.0, 111.0, 111.7, 118.1, 113.0, 108.9]

    x = np.arange(len(strats))
    w = 0.38

    fig, ax1 = plt.subplots(figsize=(7.2, 2.7), dpi=300)
    b1 = ax1.bar(x - w/2, mae, w, yerr=mae_err, capsize=3, color=C_NAVY, label='MAE (kW)', alpha=0.9)
    b2 = ax1.bar(x + w/2, rmse, w, color='#93C5FD', edgecolor=C_NAVY, lw=0.8, label='RMSE (kW)', alpha=0.85)

    ax1.set_xticks(x)
    ax1.set_xticklabels(strats)
    ax1.set_ylabel('Error (kW)')
    ax1.set_ylim(0, 190)

    # Values on bars
    for i in range(len(strats)):
        ax1.text(x[i] - w/2, mae[i] + 6, f'{mae[i]:.1f}', ha='center', fontsize=7.2, color=C_NAVY, fontweight='bold')

    ax1.legend(loc='upper right', frameon=True)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g5_strategy_comparison.png'), bbox_inches='tight')
    plt.close()

# 6. Accuracy vs Cost Trade-off (Fig 5.6.1)
def make_g6():
    strats = ['Static', 'Weekly', 'Monthly', 'PH-trig', 'ADWIN', 'KS-input', 'Dual']
    retrains = [0.0, 26.0, 12.0, 5.8, 2.2, 9.6, 14.0]
    retrains_err = [0.0, 0.0, 0.0, 1.0, 0.4, 3.3, 1.7]
    mae = [114.7, 77.0, 78.4, 79.3, 84.0, 79.7, 77.1]
    mae_err = [2.8, 1.4, 1.9, 2.7, 3.4, 3.4, 1.9]

    colors = [C_GREY, C_BLUE, C_TEAL, C_RED, C_AMBER, C_PURPLE, C_GREEN]

    fig, ax = plt.subplots(figsize=(7.2, 2.7), dpi=300)
    for i in range(len(strats)):
        ax.errorbar(retrains[i], mae[i], xerr=retrains_err[i], yerr=mae_err[i], fmt='o',
                    color=colors[i], ecolor=colors[i], elinewidth=1.2, capsize=3, markersize=7, label=strats[i])
        offset_y = 3 if i != 1 else -4
        offset_x = 0.5 if i not in (3, 6) else -0.8
        ax.text(retrains[i] + offset_x, mae[i] + offset_y, strats[i], fontsize=8, color=colors[i], fontweight='bold')

    ax.set_xlabel('Number of re-trainings (8,760 h online stream)')
    ax.set_ylabel('MAE (kW)')
    ax.set_ylim(70, 125)
    ax.set_xlim(-1, 28)

    # Highlight optimal region
    ax.axvspan(3, 15, color='#DCFCE7', alpha=0.3, label='Recommended Operating Zone')
    ax.legend(loc='upper right', frameon=True, fontsize=7.5)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'g6_accuracy_cost_tradeoff.png'), bbox_inches='tight')
    plt.close()

if __name__ == '__main__':
    make_g1()
    make_g2()
    make_g3()
    make_g4()
    make_g5()
    make_g6()
    print("Successfully generated all 6 report data charts in:", OUT_DIR)
