"""S5 Individuality — render reference.html (self-contained figure).

Four arms through the real Composite: end-state snapshots, material renewal with
the work-dependence contrast, seeded-vs-unseeded persistence, and condensed-region
area over time. The seeded individual persists; the unseeded one never consolidates
— an honest negative. matplotlib -> base64 PNG in one HTML.

Run from the workspace root:  python -m viva_autopoiesis.view_individuality
"""
import base64
import io
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from process_bigraph import allocate_core

from viva_autopoiesis import individuality as I
from viva_autopoiesis.closure import Closed

S = Path('workspace/investigations/autopoiesis/studies/s5-individuality')
ARMS = ['passive', 'sham', 'unseeded', 'seeded']
LABEL = {'passive': 'Passive (no drive)', 'sham': 'Sham (work, decoupled)',
         'unseeded': 'Unseeded (random start)', 'seeded': 'Seeded (control)'}
SHORT = {'passive': 'pass', 'sham': 'sham', 'unseeded': 'unseed', 'seeded': 'seed'}
COLORS = {'passive': '#9aa0a6', 'sham': '#e8a33d', 'unseeded': '#0969da', 'seeded': '#1a7f37'}
SEED = 11


def collect(core, arm):
    A_end = None
    times, area = [], []
    for fields, obs, acc in I.trajectory(arm, SEED, core):
        A_end = fields[0]
        times.append(obs['global_time'])
        area.append(obs['individual_area'])
    r = I.run(arm, SEED, core=core)
    return dict(A=A_end, t=times, area=area, summary=r)


def main():
    core = allocate_core()
    core.register_link('Closed', Closed)
    data = {a: collect(core, a) for a in ARMS}

    fig = plt.figure(figsize=(13, 7.4), facecolor='white')
    gs = fig.add_gridspec(2, 4, height_ratios=[1.05, 1.0], hspace=0.40, wspace=0.26)

    for j, arm in enumerate(ARMS):
        ax = fig.add_subplot(gs[0, j])
        ax.imshow(data[arm]['A'], cmap='magma', vmin=0, vmax=1, interpolation='nearest')
        b = data[arm]['summary']['individual_persists']
        ax.set_title(f"{LABEL[arm]}\nindividual {'persists' if b else 'none'}",
                     fontsize=9, color=('#1a7f37' if b else '#b42318'))
        ax.set_xticks([]); ax.set_yticks([])

    renew = {a: data[a]['summary']['replacement_flux'] for a in ARMS}
    pers = {a: data[a]['summary']['individual_persists'] for a in ARMS}
    cols = [COLORS[a] for a in ARMS]
    xs = range(len(ARMS))
    labels = [SHORT[a] for a in ARMS]

    # Row 2a: material renewal with the work-dependence contrast.
    ax = fig.add_subplot(gs[1, 0])
    ax.bar(xs, [renew[a] for a in ARMS], color=cols)
    ax.set_title('Material renewal', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5); ax.set_ylabel('synth / area·t')
    adv = renew['unseeded'] - max(renew['passive'], renew['sham'])
    ax.text(0.5, 0.94, f"unseeded−controls +{adv:.3f}", transform=ax.transAxes,
            fontsize=7.5, va='top', ha='center', bbox=dict(boxstyle='round', fc='#f4f4f4', ec='#ccc'))

    # Row 2b: persistence — seeded vs unseeded (the honest negative).
    ax = fig.add_subplot(gs[1, 1])
    ax.bar(xs, [pers[a] for a in ARMS], color=cols)
    ax.set_title('Individual persists?', fontsize=10); ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5); ax.set_ylim(0, 1.2)
    ax.set_yticks([0, 1]); ax.set_yticklabels(['no', 'yes'], fontsize=8)
    ax.text(0.5, 0.94, 'seeded yes · unseeded NO', transform=ax.transAxes, fontsize=7.5,
            va='top', ha='center', bbox=dict(boxstyle='round', fc='#fbeaea', ec='#e0b4b4'))

    # Row 2c: condensed-region area over time.
    ax = fig.add_subplot(gs[1, 2:])
    for a in ARMS:
        ax.plot(data[a]['t'], data[a]['area'], color=COLORS[a], lw=2, label=LABEL[a])
    ax.set_title('Condensed-region area over time — unseeded never consolidates', fontsize=10)
    ax.set_xlabel('time (reduced)'); ax.set_ylabel('bounded area (cells)')
    ax.legend(fontsize=7.5, loc='upper left', framealpha=0.9)

    fig.suptitle('S5 · Individuality — an honest negative: no self without a seed',
                 fontsize=13, fontweight='bold', y=0.99)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    plt.close(fig)
    png = base64.b64encode(buf.getvalue()).decode()

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>S5 · Individuality</title>
<style>body{{margin:0;background:#fff;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#1a1a1a}}
.wrap{{max-width:1120px;margin:0 auto;padding:18px 20px}}
h1{{font-size:18px;margin:0 0 4px}} p{{font-size:13px;line-height:1.5;color:#333}}
img{{width:100%;height:auto;border:1px solid #eee;border-radius:8px}}
.v{{display:inline-block;background:#b42318;color:#fff;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px}}</style>
</head><body><div class="wrap">
<h1>S5 · Individuality <span class="v">honest negative · 4/5 tests, hypothesis refuted</span></h1>
<p>Can an individual arise <b>without a seed</b>? Starting from a randomized field, coupled
chemical work does drive the <b>onset of self-production</b> — the field spontaneously
condenses and renews material (≈0.06 per area·t) that neither a <b>passive</b> nor a
work-decoupled <b>sham</b> field produces. But it never consolidates into a persistent
bounded individual: a <b>seeded</b> droplet persists at the same interaction strength, the
<b>unseeded</b> one does not. The attraction strong enough to condense a self from random
initial conditions is too strong to keep it bounded, and the weaker attraction that holds a
bounded droplet (S4) never nucleates. De novo individuation needs a further mechanism —
size control, division, or localized nucleation — pointing to S6.</p>
<img src="data:image/png;base64,{png}" alt="S5 individuality figure">
</div></body></html>"""
    (S / 'reference.html').write_text(html)
    print('wrote', S / 'reference.html', f'({len(html)//1024} KiB)')


if __name__ == '__main__':
    main()
