"""S1 numerical benchmark. Unit spacing, unit time step, periodic ring."""
import csv
import math
from pathlib import Path
from process_bigraph import Process, Composite, allocate_core

N = 32
KEYS = [f'c{i}' for i in range(N)]


class Diffusion(Process):
    config_schema = {'mobility': 'float'}

    def inputs(self):
        return dict.fromkeys(KEYS, 'float')

    outputs = inputs

    def update(self, state, interval):
        a = self.config['mobility'] * interval
        if not 0 <= a <= 0.5:
            raise ValueError('Unstable diffusion step')
        x = [state[k] for k in KEYS]
        return {k: a * (x[i-1] + x[(i+1) % N] - 2*x[i]) for i,k in enumerate(KEYS)}


def benchmark():
    core = allocate_core()
    core.register_link('PassiveDiffusion', Diffusion)
    for case, amplitude, mobility in [('wave', .5, .2), ('uniform', 0., .2), ('immobile', .5, 0.)]:
        wave = [math.sin(2*math.pi*i/N) for i in range(N)]
        state = passive_reference(amplitude,mobility)
        sim = Composite({'state':state}, core=core)
        prev = math.inf
        for t in range(101):
            x = [sim.state[k] for k in KEYS]
            energy = math.fsum(v*math.log(v)-v+1 for v in x)
            amp = amplitude*(1-4*mobility*math.sin(math.pi/N)**2)**t
            err = max(abs(v-1-amp*w) for v,w in zip(x,wave))
            assert min(x)>0 and abs(math.fsum(x)/N-1)<1e-12
            assert energy-prev < 1e-12 and err < 1e-12, (case,t,err)
            yield [case,t,math.fsum(x),energy,err,*x]
            prev = energy
            if t < 100:
                sim.run(1)


def passive_reference(amplitude=0.5, mobility=0.2):
    """Initial state for the shared no-reaction reference. Register PassiveDiffusion first."""
    wires = {k:[k] for k in KEYS}
    return {**{k:1 + amplitude*math.sin(2*math.pi*i/N) for i,k in enumerate(KEYS)},
            'diffusion': {'_type':'process','address':'local:PassiveDiffusion',
                          'config':{'mobility':mobility},'inputs':wires,'outputs':wires}}


if __name__ == '__main__':
    rows = list(benchmark())
    with Path('workspace/reports/s1-check.csv').open('w') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['case','step','mass','free_energy','max_error',*KEYS])
        writer.writerows(rows)
    print('Validated', len(rows), 'states')


