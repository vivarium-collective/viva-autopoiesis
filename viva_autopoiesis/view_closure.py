"""S4 Closure — render reference.html (self-contained figure).

Five arms through the real Composite: end-state boundary (amphiphile) snapshots,
synthesis flux and retained catalyst (with the two directional-dependency
contrasts), and boundary mass over time. matplotlib -> base64 PNG in one HTML.

Run from the workspace root:  python -m viva_autopoiesis.view_closure
"""
import base64
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from process_bigraph import allocate_core

from viva_autopoiesis import closure as C

S = Path('workspace/investigations/autopoiesis/studies/s4-closure')
ARMS = ['passive', 'sham', 'synthesis_broken', 'retention_broken', 'closed']
LABEL = {'passive': 'Passive (no drive)', 'sham': 'Sham (work, decoupled)',
         'synthesis_broken': 'Synthesis broken', 'retention_broken': 'Retention broken',
         'closed': 'Closed (both links)'}
SHORT = {'passive': 'pass', 'sham': 'sham', 'synthesis_broken': 'syn✗',
         'retention_broken': 'ret✗', 'closed': 'closed'}
COLORS = {'passive': '#9aa0a6', 'sham': '#e8a33d', 'synthesis_broken': '#8250df',
          'retention_broken': '#0969da', 'closed': '#1a7f37'}
SEED = 11


def collect(core, arm):
    A_end = C_end = None
    times, mass = [], []
    for fields, obs, acc in C.trajectory(arm, SEED, core):
        A_end, _P, C_end = fields
        times.append(obs['global_time'])
        mass.append(obs['droplet_fraction'])
    r = C.run(arm, SEED, core=core)
    return dict(A=A_end, C=C_end, t=times, mass=mass, summary=r)


def main():
    core = allocate_core()
    core.register_link('Closed', C.Closed)
    data = {a: collect(core, a) for a in ARMS}

    fig = plt.figure(figsize=(13.5, 7.4), facecolor='white')
    gs = fig.add_gridspec(2, 5, height_ratios=[1.05, 1.0], hspace=0.40, wspace=0.26)

    # Row 1: end-state boundary (amphiphile) snapshots.
    for j, arm in enumerate(ARMS):
        ax = fig.add_subplot(gs[0, j])
        ax.imshow(data[arm]['A'], cmap='magma', vmin=0, vmax=1, interpolation='nearest')
        b = data[arm]['summary']['boundary_persistence']
        ax.set_title(f"{LABEL[arm]}\nboundary {'held' if b else 'lost'}",
                     fontsize=9, color=('#1a7f37' if b else '#b42318'))
        ax.set_xticks([]); ax.set_yticks([])

    synth = {a: data[a]['summary']['synthesis_flux'] for a in ARMS}
    cret = {a: data[a]['summary']['catalyst_retained'] for a in ARMS}
    cols = [COLORS[a] for a in ARMS]
    xs = range(len(ARMS))
    labels = [SHORT[a] for a in ARMS]

    # Row 2a: synthesis flux with the direction-A contrast (synthesis needs retention).
    ax = fig.add_subplot(gs[1, 0])
    ax.bar(xs, [synth[a] for a in ARMS], color=cols)
    ax.set_title('Synthesis flux', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylabel('new boundary / area·t')
    advA = synth['closed'] - synth['retention_broken']
    ax.text(0.5, 0.94, f"closed−ret✗ +{advA:.4f}", transform=ax.transAxes, fontsize=7.5,
            va='top', ha='center', bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))

    # Row 2b: retained catalyst with the direction-B contrast (retention needs synthesis).
    ax = fig.add_subplot(gs[1, 1])
    ax.bar(xs, [cret[a] for a in ARMS], color=cols)
    ax.set_title('Retained catalyst', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylabel('C inside boundary')
    advB = cret['closed'] - cret['synthesis_broken']
    ax.text(0.5, 0.94, f"closed−syn✗ +{advB:.0f}", transform=ax.transAxes, fontsize=7.5,
            va='top', ha='center', bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))

    # Row 2c: boundary mass over time.
    ax = fig.add_subplot(gs[1, 2:])
    for a in ARMS:
        ax.plot(data[a]['t'], data[a]['mass'], color=COLORS[a], lw=2, label=LABEL[a])
    ax.set_title('Boundary mass over time — only the closed loop persists', fontsize=10)
    ax.set_xlabel('time (reduced)'); ax.set_ylabel('droplet area fraction')
    ax.legend(fontsize=7.5, loc='upper right', framealpha=0.9)

    fig.suptitle('S4 · Closure — retention and synthesis maintain each other',
                 fontsize=13, fontweight='bold', y=0.99)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>S4 · Closure</title>
<style>body{{margin:0;background:#fff;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#1a1a1a}}
.wrap{{max-width:1120px;margin:0 auto;padding:18px 20px}}
h1{{font-size:18px;margin:0 0 4px}} p{{font-size:13px;line-height:1.5;color:#333}}
img{{width:100%;height:auto;border:1px solid #eee;border-radius:8px}}
.v{{display:inline-block;background:#1a7f37;color:#fff;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px}}</style>
</head><body><div class="wrap">
<h1>S4 · Closure <span class="v">5/5 tests pass · 3 seeds</span></h1>
<p>Do retention and synthesis maintain each other? An internal catalyst is
<b>retained</b> by the condensed boundary and in turn <b>catalyses</b> synthesis of
the boundary material — an operationally closed loop. Only the <b>closed</b> arm
(both links intact) holds a bounded droplet. Breaking <b>retention</b> lets the
catalyst leak, so synthesis falls and the droplet dies; breaking <b>synthesis</b>
stops the boundary being remade, so it erodes and retention collapses with it.
Work that is present but decoupled (<b>sham</b>) is not enough. The dependency runs
both ways — the signature of operational closure.</p>
<img src="data:image/png;base64,{png}" alt="S4 closure figure">
</div></body></html>"""
    (S / 'reference.html').write_text(html)
    print('wrote', S / 'reference.html', f'({len(html)//1024} KiB)')


if __name__ == '__main__':
    main()
