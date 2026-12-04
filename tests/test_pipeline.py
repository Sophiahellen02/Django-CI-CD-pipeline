from pathlib import Path
import subprocess

import yaml

ROOT = Path(__file__).resolve().parents[1]


def workflow(name):
    return yaml.load((ROOT / '.github' / 'workflows' / name).read_text(), Loader=yaml.BaseLoader)


def test_deploy_requires_approved_main_ci():
    ci = workflow('ci.yml')
    deploy = ci['jobs']['deploy']
    assert deploy['needs'] == 'ci'
    assert "github.event_name != 'pull_request'" in deploy['if']
    assert "github.ref == 'refs/heads/main'" in deploy['if']
    assert deploy['with']['commit_sha'] == '${{ github.sha }}'
    assert ci['jobs']['ci']['runs-on'] == 'ubuntu-latest'


def test_cd_uses_self_hosted_runner_and_exact_commit():
    cd = workflow('cd.yml')
    assert list(cd['on']) == ['workflow_call']
    job = cd['jobs']['deploy']
    assert {'self-hosted', 'Linux', 'X64', 'django-deploy'} <= set(job['runs-on'])
    assert job['steps'][0]['with']['ref'] == '${{ inputs.commit_sha }}'
    assert 'scripts/deploy.sh' in job['steps'][1]['run']


def test_invalid_deploy_sha_is_rejected_before_side_effects():
    result = subprocess.run(['bash', 'scripts/deploy.sh', 'invalid'],
                            cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert 'Invalid commit SHA' in result.stderr
