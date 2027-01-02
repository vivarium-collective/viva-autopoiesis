"""S7 Adaptation — render reference.html (self-contained figure, honest negative).

Four arms through the real Composite: restricted-mean survival per arm, the
prior-stress and order contrasts against the "must be ≥ 0" adaptation line, the
internal catalyst-density gap at rechallenge, and enclosure survival over time with
the pulses shaded. Conditioning confers no benefit and leaves no internal trace.

Run from the workspace root:  python -m viva_autopoiesis.view_adaptation
"""
import base64
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from process_bigraph import allocate_core

from viva_autopoiesis import adaptation as A
from viva_autopoiesis.closure import Closed

S = Path('workspace/investigations/autopoiesis/studies/s7-adaptation')
ARMS = ['control', 'naive', 'conditioned', 'shuffled']
LABEL = {'control': 'Control', 'naive': 'Naive', 'conditioned': 'Conditioned', 'shuffled': 'Shuffled'}
COLORS = {'control': '#1a7f37', 'naive': '#8250df', 'conditioned': '#0969da', 'shuffled': '#b42318'}
SEED = 11


def collect(core, arm):
    times, enc, drive = [], [], []
    for _f, obs, acc in A.trajectory(arm, SEED, core):
        times.append(obs['global_time'])
        enc.append(obs['enclosed'])
        drive.append(obs['drive'])
    r = A.run(arm, SEED, core=core)
    return dict(t=times, enc=enc, drive=drive, summary=r)


def main():
    core = allocate_core()
    core.register_link('Closed', Closed)
    data = {a: collect(core, a) for a in ARMS}
    rms = {a: data[a]['summary']['restricted_mean_survival'] for a in ARMS}
    cin = {a: data[a]['summary']['meanCin'] for a in ARMS}
    prior_benefit = rms['conditioned'] - rms['naive']
    adapt_margin = rms['conditioned'] - rms['shuffled']

    fig = plt.figure(figsize=(12.6, 7.4), facecolor='white')
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.0], hspace=0.42, wspace=0.34)

    # (0,0) restricted-mean survival per arm
    ax = fig.add_subplot(gs[0, 0])
    xs = range(len(ARMS))
    ax.bar(xs, [rms[a] for a in ARMS], color=[COLORS[a] for a in ARMS])
    ax.set_title('Restricted-mean survival', fontsize=10)
    ax.set_xticks(list(xs)); ax.set_xticklabels([LABEL[a] for a in ARMS], fontsize=8, rotation=12)
    ax.set_ylim(0, 1.12); ax.set_ylabel('fraction of window')

    # (0,1) adaptation contrasts vs the "must be >= 0" line
    ax = fig.add_subplot(gs[0, 1])
    vals = [prior_benefit, adapt_margin]
    cols = ['#0969da' if v >= 0.05 else '#b42318' for v in [prior_benefit]] + \
           ['#0969da' if adapt_margin >= 0 else '#b42318']
    ax.bar([0, 1], vals, color=cols, width=0.6)
    ax.axhline(0, color='#333', lw=1)
    ax.axhline(0.05, color='#0969da', lw=1, ls='--')
    ax.text(0.02, 0.055, 'adaptation threshold', fontsize=7, color='#0969da')
    ax.set_title('Adaptation contrasts (both FAIL)', fontsize=10)
    ax.set_xticks([0, 1]); ax.set_xticklabels(['prior benefit\n(cond − naive)', 'order margin\n(cond − shuffled)'], fontsize=8)
    ax.set_ylim(-0.30, 0.15)
    for i, v in enumerate(vals):
        ax.text(i, v + (0.01 if v >= 0 else -0.03), f'{v:+.2f}', ha='center', fontsize=9,
                color=('#b42318' if (i == 0 and v < 0.05) or (i == 1 and v < 0) else '#0969da'))

    # (0,2) internal memory gap: catalyst density conditioned vs naive
    ax = fig.add_subplot(gs[0, 2])
    ax.bar([0, 1], [cin['naive'], cin['conditioned']], color=['#8250df', '#0969da'], width=0.6)
    ax.set_title('Enclosure catalyst density\nat rechallenge (no change)', fontsize=10)
    ax.set_xticks([0, 1]); ax.set_xticklabels(['naive', 'conditioned'], fontsize=8)
    lo = min(cin['naive'], cin['conditioned'])
    ax.set_ylim(lo - 0.02, lo + 0.03)
    ax.text(0.5, 0.92, f'Δ = {abs(cin["conditioned"]-cin["naive"]):.3f}', transform=ax.transAxes,
            ha='center', va='top', fontsize=8, bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))
    ax.set_ylabel('meanCin')

    # (1,:) enclosure survival over time with pulses shaded
    ax = fig.add_subplot(gs[1, :])
    for a in ARMS:
        ax.plot(data[a]['t'], data[a]['enc'], color=COLORS[a], lw=2, label=LABEL[a])
    for a, alpha in (('shuffled', 0.07), ('conditioned', 0.10)):
        t = np.array(data[a]['t']); dr = np.array(data[a]['drive'])
        ax.fill_between(t, 0, 1.05, where=(dr < 0.5), color=COLORS[a], alpha=alpha, step='mid')
    ax.set_title('Enclosure survival over time (conditioning + rechallenge pulses shaded)', fontsize=10)
    ax.set_xlabel('time (reduced)'); ax.set_ylabel('present (0/1)')
    ax.set_ylim(-0.05, 1.15); ax.legend(fontsize=8, loc='lower left', ncol=4, framealpha=0.9)

    fig.suptitle('S7 · Adaptation — prior stress does not improve rechallenge survival (no adaptive memory)',
                 fontsize=13, fontweight='bold', y=0.99)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>S7 · Adaptation</title>
<style>body{{margin:0;background:#fff;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#1a1a1a}}
.wrap{{max-width:1080px;margin:0 auto;padding:18px 20px}}
h1{{font-size:18px;margin:0 0 4px}} p{{font-size:13px;line-height:1.5;color:#333}}
img{{width:100%;height:auto;border:1px solid #eee;border-radius:8px}}
.v{{display:inline-block;background:#9a3412;color:#fff;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px}}</style>
</head><body><div class="wrap">
<h1>S7 · Adaptation <span class="v">honest negative · hypothesis refuted · 3 seeds</span></h1>
<p>Does exposure improve subsequent viability? A stable individual is given a <b>mild</b>
conditioning pulse, allowed to recover, has its surroundings <b>washed</b> to a common fuel
level (so it carries no stored advantage), then meets a <b>severe</b> rechallenge. Its
restricted-mean survival is compared to a <b>naive</b> individual given the same rechallenge
and to an order-<b>shuffled</b> twin (same two stresses, opposite order). The answer is
<b>no</b>: prior conditioning changes survival by about one point in a hundred, and the
conditioned order does <b>not</b> beat the shuffled one — it loses to it, by <i>recency</i>
(the shuffled twin met its severe stress earlier and recovered), not by priming. The reason
is mechanistic: after conditioning and wash-out the enclosure is in the <b>same internal
state</b> as a naive one (same catalyst density), so there is nothing for the order of
experience to act on. The minimal driven-closure individual has <b>no adaptive memory</b> —
completing the arc: self-production (S3), closure (S4) and repair (S6), but neither de-novo
individuation (S5) nor adaptive memory (S7).</p>
<img src="data:image/png;base64,{png}" alt="S7 adaptation figure">
</div></body></html>"""
    (S / 'reference.html').write_text(html)
    print('wrote', S / 'reference.html', f'({len(html)//1024} KiB)')


if __name__ == '__main__':
    main()
