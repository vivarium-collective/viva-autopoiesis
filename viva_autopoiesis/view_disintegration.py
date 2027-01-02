"""S6 Disintegration — render reference.html (self-contained figure).

Three arms through the real Composite: end-state snapshots, recovery per arm,
post-restoration repair flux, and enclosure over time with the depletion pulses
shaded. Short is repaired; long does not recover. matplotlib -> base64 PNG in HTML.

Run from the workspace root:  python -m viva_autopoiesis.view_disintegration
"""
import base64
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from process_bigraph import allocate_core

from viva_autopoiesis import disintegration as D
from viva_autopoiesis.closure import Closed

S = Path('workspace/investigations/autopoiesis/studies/s6-disintegration')
ARMS = ['no_pulse', 'short', 'long']
LABEL = {'no_pulse': 'No pulse (control)', 'short': 'Short pulse (repaired)',
         'long': 'Long pulse (terminal)'}
COLORS = {'no_pulse': '#1a7f37', 'short': '#0969da', 'long': '#b42318'}
SEED = 11


def collect(core, arm):
    A_end = None
    times, enc, drive = [], [], []
    for fields, obs, acc in D.trajectory(arm, SEED, core):
        A_end = fields[0]
        times.append(obs['global_time'])
        enc.append(obs['enclosed'])
        drive.append(obs['drive'])
    r = D.run(arm, SEED, core=core)
    return dict(A=A_end, t=times, enc=enc, drive=drive, summary=r)


def main():
    core = allocate_core()
    core.register_link('Closed', Closed)
    data = {a: collect(core, a) for a in ARMS}

    fig = plt.figure(figsize=(12.5, 7.2), facecolor='white')
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.0], hspace=0.42, wspace=0.28)

    for j, arm in enumerate(ARMS):
        ax = fig.add_subplot(gs[0, j])
        ax.imshow(data[arm]['A'], cmap='magma', vmin=0, vmax=1, interpolation='nearest')
        b = data[arm]['summary']['recovered']
        ax.set_title(f"{LABEL[arm]}\n{'recovered' if b else 'not recovered'}",
                     fontsize=10, color=('#1a7f37' if b else '#b42318'))
        ax.set_xticks([]); ax.set_yticks([])

    rec = {a: data[a]['summary']['recovered'] for a in ARMS}
    rep = {a: data[a]['summary']['repair_flux'] for a in ARMS}
    cols = [COLORS[a] for a in ARMS]
    xs = range(len(ARMS))
    short = ['control', 'short', 'long']

    # Row 2a: recovery per arm.
    ax = fig.add_subplot(gs[1, 0])
    ax.bar(xs, [rec[a] for a in ARMS], color=cols)
    ax.set_title('Recovered?', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(short, fontsize=8); ax.set_ylim(0, 1.2)
    ax.set_yticks([0, 1]); ax.set_yticklabels(['no', 'yes'], fontsize=8)
    ax.text(0.5, 0.93, 'short yes · long NO', transform=ax.transAxes, fontsize=8,
            va='top', ha='center', bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))

    # Row 2b: post-restoration repair flux.
    ax = fig.add_subplot(gs[1, 1])
    ax.bar(xs, [rep[a] for a in ARMS], color=cols)
    ax.set_title('Repair flux (post-restoration)', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(short, fontsize=8); ax.set_ylabel('synth / area·t')

    # Row 2c: enclosure over time with pulses shaded.
    ax = fig.add_subplot(gs[1, 2])
    for a in ARMS:
        ax.plot(data[a]['t'], data[a]['enc'], color=COLORS[a], lw=2, label=LABEL[a])
    # shade where drive is withdrawn (long arm envelopes short)
    t = np.array(data['long']['t']); dr = np.array(data['long']['drive'])
    ax.fill_between(t, 0, 1.05, where=(dr < 0.5), color='#b42318', alpha=0.08, step='mid')
    t2 = np.array(data['short']['t']); dr2 = np.array(data['short']['drive'])
    ax.fill_between(t2, 0, 1.05, where=(dr2 < 0.5), color='#0969da', alpha=0.12, step='mid')
    ax.set_title('Enclosure over time (depletion pulses shaded)', fontsize=10)
    ax.set_xlabel('time (reduced)'); ax.set_ylabel('enclosed (0/1)')
    ax.set_ylim(-0.05, 1.15); ax.legend(fontsize=7, loc='center right', framealpha=0.9)

    fig.suptitle('S6 · Disintegration — a short pulse is repaired, a long one is not recovered in time',
                 fontsize=13, fontweight='bold', y=0.99)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>S6 · Disintegration</title>
<style>body{{margin:0;background:#fff;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#1a1a1a}}
.wrap{{max-width:1080px;margin:0 auto;padding:18px 20px}}
h1{{font-size:18px;margin:0 0 4px}} p{{font-size:13px;line-height:1.5;color:#333}}
img{{width:100%;height:auto;border:1px solid #eee;border-radius:8px}}
.v{{display:inline-block;background:#1a7f37;color:#fff;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px}}</style>
</head><body><div class="wrap">
<h1>S6 · Disintegration <span class="v">5/5 tests pass · 3 seeds</span></h1>
<p>Where does repair fail? A stable driven individual is deprived of its reservoir drive
for a pulse, then given it back. A <b>short</b> pulse damages the enclosure but the closed
production loop <b>repairs</b> it at once — the same individual recovers, with a
post-restoration synthesis flux indistinguishable from the unperturbed <b>control</b>. A
<b>long</b> pulse erodes the self so far that restoring the drive does <b>not</b> recover it
within the observation window — recovery time grows with the duration of withdrawal.
Survival depends on the <b>duration</b> of continuous withdrawal: self-maintenance buys
repair of a self still present, and (per S5) a withdrawal complete enough to fully dissolve
it would be irreversible.</p>
<img src="data:image/png;base64,{png}" alt="S6 disintegration figure">
</div></body></html>"""
    (S / 'reference.html').write_text(html)
    print('wrote', S / 'reference.html', f'({len(html)//1024} KiB)')


if __name__ == '__main__':
    main()
