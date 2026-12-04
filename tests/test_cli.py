import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CMD=[sys.executable,str(ROOT/'scripts/upaw.py')]


def run(*argv):
    return subprocess.run([*CMD,*map(str,argv)],capture_output=True,text=True)


class CliTests(unittest.TestCase):
    def test_version(self):
        p=run('version')
        self.assertEqual(p.returncode,0)
        self.assertEqual(json.loads(p.stdout)['version'],'4.2.3')

    def test_skills_resolve_without_workspace(self):
        p=run('skills-resolve','--tags','media,recovery')
        self.assertEqual(p.returncode,0)
        self.assertIn('constitution',[x['id'] for x in json.loads(p.stdout)['skills']])

    def test_doctor_does_not_create_state(self):
        with tempfile.TemporaryDirectory() as d:
            p=run('--workspace',d,'doctor')
            self.assertEqual(p.returncode,0)
            self.assertFalse((Path(d)/'.upaw').exists())

    def test_double_init_fails(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run('--workspace',d,'init').returncode,0)
            self.assertEqual(run('--workspace',d,'init').returncode,2)

    def test_gate_exit_code_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run('--workspace',d,'init').returncode,0)
            for command,name in [('goal-create','goal.json'),('work-create','work.json')]:
                p=run('--workspace',d,command,'--file',str(ROOT/'samples'/name))
                self.assertEqual(p.returncode,0,p.stderr)
            p=run('--workspace',d,'gate','WORK-001')
            self.assertEqual(p.returncode,2)
            self.assertFalse(json.loads(p.stdout)['ok'])

    def test_example_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            args=['--workspace',d]
            self.assertEqual(run(*args,'init').returncode,0)
            for command,name in [('goal-create','goal.json'),('work-create','work.json')]:
                self.assertEqual(run(*args,command,'--file',str(ROOT/'samples'/name)).returncode,0)
            self.assertEqual(run(*args,'work-claim','WORK-001','--owner','agent-main').returncode,0)
            (Path(d)/'result.json').write_text('{"passed":true}')
            for command,name in [('artifact-add','artifact.json'),('evidence-add','evidence.json'),('review-add','review.json')]:
                p=run(*args,command,'--file',str(ROOT/'samples'/name))
                self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(run(*args,'work-transition','WORK-001','--state','review').returncode,0)
            self.assertEqual(run(*args,'gate','WORK-001').returncode,0)
            self.assertEqual(run(*args,'finish','WORK-001').returncode,0)
            self.assertEqual(run(*args,'goal-close','GOAL-001').returncode,0)
            self.assertEqual(run(*args,'audit-verify').returncode,0)

    def test_local_command_cli_requires_exact_job_id_before_execution(self):
        with tempfile.TemporaryDirectory() as d:
            args=['--workspace',d]
            self.assertEqual(run(*args,'init').returncode,0)
            self.assertEqual(run(*args,'durable-init').returncode,0)
            task_path=Path(d)/'task.json'
            task_path.write_text(json.dumps({'task_id':'T','title':'Local test','objective':'Check result',
                                              'done_when':['Result checked'],'signals':{'risk':'low'}}))
            self.assertEqual(run(*args,'task-create','--file',task_path).returncode,0)
            job_path=Path(d)/'job.json'
            job_path.write_text(json.dumps({'job_id':'J','task_id':'T','kind':'local-command',
                'argv':[sys.executable,'-c',"from pathlib import Path; Path('sentinel.txt').write_text('ran')"],
                'timeout_seconds':3}))
            self.assertEqual(run(*args,'job-submit','--file',job_path).returncode,0)

            broad_claim=run(*args,'worker-claim','--owner','external','--allow-local-commands')
            self.assertEqual(broad_claim.returncode,2)
            self.assertEqual(json.loads(run(*args,'job-show','J').stdout)['job']['state'],'queued')

            broad_opt_in=run(*args,'worker-once','--allow-local-commands')
            self.assertEqual(broad_opt_in.returncode,0,broad_opt_in.stderr)
            self.assertFalse((Path(d)/'sentinel.txt').exists())
            state=json.loads(run(*args,'job-show','J').stdout)['job']['state']
            self.assertEqual(state,'queued')

            exact_opt_in=run(*args,'worker-once','--allow-local-commands','--job-id','J')
            self.assertEqual(exact_opt_in.returncode,0,exact_opt_in.stderr)
            self.assertTrue((Path(d)/'sentinel.txt').is_file())

if __name__=='__main__':
    unittest.main()
