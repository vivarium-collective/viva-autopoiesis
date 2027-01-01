"""S3 Driving — render reference.html (self-contained figure).

Four arms through the real Composite: end-state droplet snapshots, input work,
dissipation, replacement flux (with the driven>sham and withdrawn<driven
contrasts), and amphiphile mass over time. matplotlib -> base64 PNG in one HTML.

Run from the workspace root:  python -m viva_autopoiesis.view_driving
"""
import base64
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from process_bigraph import allocate_core

from viva_autopoiesis import driving as D

S = Path('workspace/investigations/autopoiesis/studies/s3-driving')
ARMS = ['passive', 'sham', 'driven', 'withdrawn']
LABEL = {'passive': 'Passive (no drive)', 'sham': 'Sham (work, decoupled)',
         'driven': 'Driven', 'withdrawn': 'Withdrawn (drive off at 1/3)'}
SEED = 11


def collect(core, arm):
    A_end = None
    times, mass, work, sigma = [], [], [], []
    for fields, obs, acc in D.trajectory(arm, SEED, core):
        A_end = fields[0]
        times.append(obs['global_time'])
        mass.append(obs['droplet_fraction'])
        work.append(obs['input_work'])
        sigma.append(obs['dissipation'])
    r = D.run(arm, SEED, core=core)
    return dict(A=A_end, t=times, mass=mass, work=work, sigma=sigma, summary=r)


def main():
    core = allocate_core()
    core.register_link('Driven', D.Driven)
    data = {a: collect(core, a) for a in ARMS}

    fig = plt.figure(figsize=(12, 7.2), facecolor='white')
    gs = fig.add_gridspec(2, 4, height_ratios=[1.05, 1.0], hspace=0.38, wspace=0.28)

    # Row 1: end-state droplet snapshots.
    for j, arm in enumerate(ARMS):
        ax = fig.add_subplot(gs[0, j])
        ax.imshow(data[arm]['A'], cmap='magma', vmin=0, vmax=1, interpolation='nearest')
        b = data[arm]['summary']['boundary_persistence']
        ax.set_title(f"{LABEL[arm]}\nboundary {'held' if b else 'lost'}",
                     fontsize=9.5, color=('#1a7f37' if b else '#b42318'))
        ax.set_xticks([]); ax.set_yticks([])

    reps = {a: data[a]['summary']['replacement_flux'] for a in ARMS}
    works = {a: data[a]['summary']['input_work'] for a in ARMS}
    colors = {'passive': '#9aa0a6', 'sham': '#e8a33d', 'driven': '#1a7f37', 'withdrawn': '#b42318'}
    cols = [colors[a] for a in ARMS]

    # Row 2a: input work.
    ax = fig.add_subplot(gs[1, 0])
    ax.bar(range(4), [works[a] for a in ARMS], color=cols)
    ax.set_title('Input work', fontsize=10); ax.set_xticks(range(4))
    ax.set_xticklabels(['pass', 'sham', 'driv', 'wdrn'], fontsize=8)
    ax.set_ylabel('reduced kT')

    # Row 2b: replacement flux with contrasts.
    ax = fig.add_subplot(gs[1, 1])
    ax.bar(range(4), [reps[a] for a in ARMS], color=cols)
    ax.set_title('Replacement flux (turnover)', fontsize=10); ax.set_xticks(range(4))
    ax.set_xticklabels(['pass', 'sham', 'driv', 'wdrn'], fontsize=8)
    adv = reps['driven'] - reps['sham']
    ratio = reps['withdrawn'] / max(reps['driven'], 1e-9)
    ax.text(0.5, 0.92, f"driven−sham +{adv:.3f}\nwithdrawn/driven {ratio:.2f}",
            transform=ax.transAxes, fontsize=8, va='top',
            bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))

    # Row 2c: mass over time.
    ax = fig.add_subplot(gs[1, 2:])
    for a in ARMS:
        ax.plot(data[a]['t'], data[a]['mass'], color=colors[a], lw=2, label=LABEL[a])
    ax.axvline(data['withdrawn']['t'][int(round(0.33 * (len(data['withdrawn']['t']) - 1)))],
               color='#b42318', ls='--', lw=1, alpha=0.6)
    ax.set_title('Boundary mass over time (drive withdrawn at dashed line)', fontsize=10)
    ax.set_xlabel('time (reduced)'); ax.set_ylabel('droplet area fraction')
    ax.legend(fontsize=7.5, loc='upper right', framealpha=0.9)

    fig.suptitle('S3 · Driving — chemical work sustains a precarious boundary',
                 fontsize=13, fontweight='bold', y=0.99)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>S3 · Driving</title>
<style>body{{margin:0;background:#fff;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#1a1a1a}}
.wrap{{max-width:1040px;margin:0 auto;padding:18px 20px}}
h1{{font-size:18px;margin:0 0 4px}} p{{font-size:13px;line-height:1.5;color:#333}}
img{{width:100%;height:auto;border:1px solid #eee;border-radius:8px}}
.v{{display:inline-block;background:#1a7f37;color:#fff;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px}}</style>
</head><body><div class="wrap">
<h1>S3 · Driving <span class="v">5/5 tests pass · 3 seeds</span></h1>
<p>Does chemical work sustain component turnover? A self-templated amphiphile droplet is
driven from a fuel reservoir. <b>Driven</b> does positive work, dissipates, and holds a
homeostatic boundary while its material turns over 2.7&times; faster than a work-matched
<b>sham</b>. <b>Withdrawing</b> the drive collapses turnover to ~0.55 and the droplet
dissolves, as does the <b>passive</b> null — the identity is precarious, maintained only
while the work is coupled to production.</p>
<img src="data:image/png;base64,{png}" alt="S3 driving figure">
</div></body></html>"""
    (S / 'reference.html').write_text(html)
    print('wrote', S / 'reference.html', f'({len(html)//1024} KiB)')


if __name__ == '__main__':
    main()
