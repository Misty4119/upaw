"""Real option-layer tests: state, fencing, permission, receipts, package installation."""
import json
import tempfile
import unittest
from pathlib import Path
import shutil
from unittest.mock import patch
from datetime import datetime, timezone, timedelta
from dataclasses import asdict

from upaw.core import Store, init, WorkflowError, object_digest, digest, VERSION
from upaw.v4 import task_create, task_transition
from upaw.durable import (runtime_init, submit_job, claim_job, run_once, finish_claim,
                          heartbeat, list_jobs, prepare_effect, show_effect, dispatch_effect, reconcile_effect, capsule)
from upaw.adapters import Operation, AuthorityDecision, EffectReceipt
from upaw.portable import profiles, capability_report, install, uninstall, destination, verify_source_package

class Host:
    def __init__(self, *, allow=True, fail=False, verify=True, stale=False):
        self.allow=allow;self.fail=fail;self.verified=verify;self.stale=stale;self.executions=0
    def evaluate(self, op):
        return AuthorityDecision(self.allow,'host-policy-v1',op.principal_ref,object_digest(asdict(op)),
             (datetime.now(timezone.utc)+timedelta(seconds=(-1 if self.stale else 100))).isoformat(),'host-scoped decision')
    def dispatch(self, op, idem_key, authority):
        self.executions+=1
        if self.fail: raise RuntimeError('lost provider acknowledgment')
        return EffectReceipt('test-provider','op-1',op.arguments_digest,'applied',datetime.now(timezone.utc).isoformat(),'receipt-1','test-signed')
    def verify(self, op, receipt):return self.verified

class NewRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/'safe.txt').write_bytes(b'hello UPAW\n')
        init(self.root)
        self.s=Store(self.root)
        self.addCleanup(self.s.close)
        task_create(self.s,{'task_id':'T-1','title':'Verify local file','objective':'Review a local artifact',
                  'done_when':['Expected file reviewed'],'signals':{'steps':2,'pattern':'audit','risk':'low'}})
        runtime_init(self.s)
    def submit_file(self, jid='J-1', **kwargs):
        return submit_job(self.s,{'job_id':jid,'task_id':'T-1','kind':'file-sha256','path':'safe.txt',**kwargs})
    def prepare(self, idem='key-1', eid='E-1'):
        return prepare_effect(self.s,{'effect_id':eid,'task_ref':'T-1','idempotency_key':idem,
                'principal_ref':'principal-1','action':'create','resource':'remote/test',
                'arguments_digest':'a'*64,'risk':'standard'})
    def test_readonly_job_executes_and_stores_digest(self):
        self.submit_file()
        res=run_once(self.s)
        self.assertTrue(res['ok']);self.assertEqual(res['state'],'checked')
        self.assertEqual(res['result']['sha256'],digest(b'hello UPAW\n'))
        self.assertEqual(list_jobs(self.s)['jobs'][0]['owner'],None)
    def test_digest_mismatch_is_failure(self):
        self.submit_file(expected_sha256='0'*64)
        res=run_once(self.s)
        self.assertFalse(res['ok']);self.assertEqual(res['state'],'failed')
    def test_multiple_jobs_per_task_duplicate_id_denied(self):
        self.submit_file()
        self.submit_file('J-2')
        self.assertEqual(len(list_jobs(self.s)['jobs']),2)
        with self.assertRaises(Exception):self.submit_file('J-1')
    def test_local_command_fails_closed_without_operator_flag(self):
        submit_job(self.s,{'job_id':'J-1','task_id':'T-1','kind':'local-command','argv':['python','--version']})
        res=run_once(self.s)
        self.assertFalse(res['claimed'])
        self.assertEqual(list_jobs(self.s)['jobs'][0]['state'],'queued')
    def test_operator_command_no_shell_and_result_is_not_attestation(self):
        import sys
        submit_job(self.s,{'job_id':'J-1','task_id':'T-1','kind':'local-command',
                            'argv':[sys.executable,'-c',"print('test-only')"], 'timeout_seconds':3})
        res=run_once(self.s,allow_commands=True,job_id='J-1')
        self.assertTrue(res['ok']);self.assertEqual(res['state'],'awaiting_review')
        self.assertNotIn('test-only',json.dumps(res))
    def test_stale_lease_cannot_finish(self):
        self.submit_file()
        claim=claim_job(self.s,'owner-A',ttl_seconds=60)['job']
        with self.s.tx():self.s.conn.execute('UPDATE runtime_jobs SET lease_until=0 WHERE id=?',('J-1',))
        with self.assertRaises(WorkflowError):finish_claim(self.s,'J-1','owner-A',claim['epoch'],'checked',{'ok':True})
        second=claim_job(self.s,'owner-B')['job']
        self.assertGreater(second['epoch'],claim['epoch'])
        with self.assertRaises(WorkflowError):finish_claim(self.s,'J-1','owner-A',claim['epoch'],'checked',{'ok':True})
    def test_heartbeat_requires_epoch_owner_and_unexpired(self):
        self.submit_file()
        claimed=claim_job(self.s,'owner-A')['job']
        with self.assertRaises(WorkflowError):heartbeat(self.s,'J-1','owner-B',claimed['epoch'])
        with self.assertRaises(WorkflowError):heartbeat(self.s,'J-1','owner-A',claimed['epoch']+1)
        self.assertTrue(heartbeat(self.s,'J-1','owner-A',claimed['epoch'])['ok'])
    def test_abandoned_command_is_uncertain_and_not_retried(self):
        submit_job(self.s,{'job_id':'J-1','task_id':'T-1','kind':'local-command','argv':['python','--version']})
        claim=claim_job(self.s,'owner-A',allow_commands=True,job_id='J-1')['job']
        with self.s.tx():self.s.conn.execute('UPDATE runtime_jobs SET lease_until=0 WHERE id=?',('J-1',))
        self.assertFalse(claim_job(self.s,'owner-B',allow_commands=True,job_id='J-1')['claimed'])
        self.assertEqual(list_jobs(self.s)['jobs'][0]['state'],'uncertain')
    def test_readonly_reclaim_stops_at_attempt_budget(self):
        self.submit_file(max_attempts=2)
        for owner in ['A','B']:
            self.assertTrue(claim_job(self.s,owner)['claimed'])
            with self.s.tx():self.s.conn.execute('UPDATE runtime_jobs SET lease_until=0 WHERE id=?',('J-1',))
        self.assertFalse(claim_job(self.s,'C')['claimed'])
        self.assertEqual(list_jobs(self.s)['jobs'][0]['state'],'failed')
    def test_effect_denied_never_dispatched(self):
        self.prepare();host=Host(allow=False)
        with self.assertRaises(Exception):dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertEqual(host.executions,0)
        self.assertEqual(show_effect(self.s,'E-1')['effect']['status'],'prepared')
    def test_effect_no_policy_never_dispatched(self):
        self.prepare();host=Host()
        with self.assertRaises(WorkflowError):dispatch_effect(self.s,'E-1',policy=None,executor=host,verifier=host)
    def test_effect_requires_exact_scope_and_fresh_decision(self):
        self.prepare();host=Host(stale=True)
        with self.assertRaises(WorkflowError):dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertEqual(host.executions,0)
    def test_effect_receipt_verified_and_cannot_repeat(self):
        self.prepare();host=Host()
        out=dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertTrue(out['ok']);self.assertEqual(host.executions,1)
        with self.assertRaises(WorkflowError):dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertEqual(host.executions,1)
        self.assertEqual(show_effect(self.s,'E-1')['effect']['status'],'verified')
    def test_effect_lost_reply_stays_uncertain_never_replayed(self):
        self.prepare();host=Host(fail=True)
        res=dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertEqual(res['status'],'uncertain')
        with self.assertRaises(WorkflowError):dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        self.assertEqual(host.executions,1)
    def test_host_can_reconcile_uncertain_using_verified_provider_receipt(self):
        self.prepare();host=Host(fail=True)
        dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        receipt=EffectReceipt('test-provider','op-from-lookup','a'*64,'applied',datetime.now(timezone.utc).isoformat(),'provider-proof','trusted')
        res=reconcile_effect(self.s,'E-1',receipt,verifier=Host())
        self.assertTrue(res['ok']);self.assertEqual(show_effect(self.s,'E-1')['effect']['status'],'verified')
        self.assertEqual(host.executions,1)
    def test_reconciliation_rejects_unverified_or_wrong_receipt(self):
        self.prepare();host=Host(fail=True)
        dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)
        forged=EffectReceipt('provider','unknown','0'*64,'applied',datetime.now(timezone.utc).isoformat(),'fake','none')
        with self.assertRaises(WorkflowError):reconcile_effect(self.s,'E-1',forged,verifier=Host())
        aligned=EffectReceipt('provider','op','a'*64,'applied',datetime.now(timezone.utc).isoformat(),'proof','trusted')
        with self.assertRaises(WorkflowError):reconcile_effect(self.s,'E-1',aligned,verifier=Host(verify=False))
        self.assertEqual(show_effect(self.s,'E-1')['effect']['status'],'uncertain')
    def test_external_effect_blocks_lightweight_completion(self):
        self.prepare()
        task_transition(self.s,'T-1','running')
        task_transition(self.s,'T-1','review')
        with self.assertRaises(WorkflowError):task_transition(self.s,'T-1','completed',evidence_summary='Done')

    def test_effect_unverifiable_receipt_uncertain(self):
        self.prepare();host=Host(verify=False)
        self.assertEqual(dispatch_effect(self.s,'E-1',policy=host,executor=host,verifier=host)['status'],'uncertain')
    def test_duplicate_idempotency_key_rejected(self):
        self.prepare()
        with self.assertRaises(Exception):self.prepare(idem='key-1',eid='E-2')
    def test_capsule_has_scope_and_blockers(self):
        self.submit_file();self.prepare()
        c=capsule(self.s,'T-1')
        self.assertFalse(c['ok']);self.assertTrue(any('Effect' in x for x in c['blockers']))
        self.assertIn('Not transferable',c['authority'])
    def test_runtime_opt_in_does_not_change_core_schema(self):
        self.assertEqual(self.s.conn.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()[0],'2')
        self.assertTrue(self.s.audit_verify()['ok'])

class PortableTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def test_profiles_and_probe_are_non_authoritative(self):
        self.assertIn('codex',[p['id'] for p in profiles()['profiles']])
        d=capability_report(self.root,'generic')
        self.assertIn('host permissions',d['not_inferred'])
    def test_managed_install_dry_apply_quarantine(self):
        target=destination(self.root,'generic')
        self.assertFalse(install(target=self.root)['applied']);self.assertFalse(target.exists())
        r=install(target=self.root,apply=True)
        self.assertTrue(r['applied']);self.assertTrue((target/'SKILL.md').is_file())
        self.assertTrue((target/'.agents/plugins/marketplace.json').is_file())
        self.assertTrue(uninstall(target=self.root)['ok']);self.assertTrue(target.is_dir())
        d=uninstall(target=self.root,apply=True)
        self.assertTrue(Path(d['quarantine']).is_dir());self.assertFalse(target.exists())
    def test_install_refuses_unmanaged_overwrite(self):
        d=destination(self.root,'generic');d.mkdir();(d/'file.txt').write_text('user owned')
        with self.assertRaises(WorkflowError):install(target=self.root,apply=True,replace=True)
        self.assertEqual((d/'file.txt').read_text(),'user owned')
    def test_managed_replace_keeps_backup(self):
        install(target=self.root,apply=True)
        res=install(target=self.root,apply=True,replace=True)
        self.assertTrue(Path(res['backup']).is_dir())
    def test_install_refuses_tampered_source(self):
        source=Path(__file__).resolve().parents[1]
        mutated=self.root/'tampered-source'
        shutil.copytree(source,mutated,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache'))
        (mutated/'README.md').write_text('altered without manifest')
        with patch('upaw.portable._source_root',return_value=mutated):
            with self.assertRaises(WorkflowError):install(target=self.root,apply=True)
        self.assertFalse(destination(self.root,'generic').exists())
    def test_source_package_rejects_oversized_single_member_before_hashing(self):
        source=self.root/'oversized-file';source.mkdir()
        members={'SKILL.md':b'x','scripts/upaw.py':b'x','src/upaw/core.py':b'x','large.bin':b'123456'}
        import hashlib
        for rel,data in members.items():
            p=source/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        manifest={'package':'universal-persistent-agent-workflow','version':VERSION,'files':[
            {'path':rel,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)} for rel,data in members.items()]}
        (source/'MANIFEST.json').write_text(json.dumps(manifest),encoding='utf-8')
        with patch('upaw.portable.MAX_MEMBER_BYTES',5),patch('upaw.portable.file_digest') as hash_file:
            with self.assertRaisesRegex(WorkflowError,'too large'):
                verify_source_package(source)
            hash_file.assert_not_called()
    def test_source_package_rejects_aggregate_size_before_hashing(self):
        source=self.root/'oversized-total';source.mkdir()
        members={'SKILL.md':b'x','scripts/upaw.py':b'x','src/upaw/core.py':b'x','one.bin':b'1234','two.bin':b'5678'}
        import hashlib
        for rel,data in members.items():
            p=source/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        manifest={'package':'universal-persistent-agent-workflow','version':VERSION,'files':[
            {'path':rel,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)} for rel,data in members.items()]}
        (source/'MANIFEST.json').write_text(json.dumps(manifest),encoding='utf-8')
        with patch('upaw.portable.MAX_MEMBER_BYTES',100),patch('upaw.portable.MAX_ARCHIVE_BYTES',10),patch('upaw.portable.file_digest') as hash_file:
            with self.assertRaisesRegex(WorkflowError,'total size'):
                verify_source_package(source)
            hash_file.assert_not_called()
    def test_symlink_target_rejected(self):
        link=self.root/'link';link.symlink_to(self.root,target_is_directory=True)
        with self.assertRaises(WorkflowError):destination(link,'generic')

if __name__=='__main__':unittest.main()
