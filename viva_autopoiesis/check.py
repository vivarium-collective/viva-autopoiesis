"""Read-only regression check for the recorded S1 release."""
import shutil
import tempfile
from pathlib import Path
import yaml
from discovery_engine.study.evaluator import compute_outcomes
from discovery_engine.study.verdict import roll_up_verdict
from .s1 import S

with tempfile.TemporaryDirectory() as root:
    folder=Path(root)/S.name
    shutil.copytree(S,folder)
    path=folder/'study.yaml'
    spec=yaml.safe_load(path.read_text())
    for run in spec['runs']:
        run.pop('computed_outcomes',None)
    path.write_text(yaml.safe_dump(spec,sort_keys=False))
    summary=compute_outcomes(folder,ws_root=Path.cwd())
    graded=yaml.safe_load(path.read_text())
    assert summary['tests_code']==24
    assert roll_up_verdict(graded)['result']=='passed'
    assert all(r['computed_outcomes'][t['name']]['result']=='PASS'
               for r in graded['runs'] for t in graded['behavior_tests'])
    print(summary)
