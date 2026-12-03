import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from upaw.core import Store, WorkflowError, init
from upaw.validators import validate
from upaw.skills import catalog, resolve


def goal(id='G'):
    return {'goal_id': id,'title': 'Do bounded work', 'objective': 'Create validated local deliverables','success_criteria': ['bounded and verified output']}


def work(id='W', risk='standard', mode='objective', deps=(), check=None, goal_id='G'):
    c = {'id': 'C', 'description':'Deliverable meets a predeclared check', 'mode': mode}
    if mode != 'human':
        c['validation'] = check or {'kind': 'json_pointer_equals', 'pointer':'/passed', 'expected':True}
    return {'work_id':id,'goal_id':goal_id,'title':'Bounded task','risk':risk,'depends_on':list(deps),'criteria':[c]}


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        init(self.root)
        self.store = Store(self.root)
        self.store.goal_create(goal())

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def task(self, id='W', risk='standard', mode='objective', deps=(), check=None):
        self.store.work_create(work(id, risk, mode, deps, check))
        self.store.work_claim(id, 'owner')
        return id

    def artifact(self, id='A', wid='W', content='{"passed": true}', filename='result.json'):
        (self.root / filename).write_text(content)
        return self.store.artifact_add({'artifact_id':id,'work_id':wid,'kind':'local','media_type':'application/json', 'path':filename})

    def evidence(self, id='E', wid='W', artifact_id='A', outcome='PASS', origin='local-file'):
        return self.store.evidence_add({'evidence_id':id,'work_id':wid,'criterion_id':'C','artifact_id':artifact_id,'origin':origin,'outcome':outcome, 'method':'observed file','summary':'bounded check'})

    def review(self, name='reviewer', verdict='approve', id='R', wid='W'):
        return self.store.review_add({'review_id':id,'work_id':wid,'reviewer':name,'verdict':verdict,'lens':'quality', 'summary':'actually reviewed'})

    def accept(self, name='acceptor', verdict='accept', id='D', wid='W'):
        return self.store.decision_add({'decision_id':id,'work_id':wid,'criterion_id':'C','actor':name,'verdict':verdict,'reason':'recorded judgment'})

    def ready(self, risk='standard', mode='objective', check=None):
        self.task(risk=risk, mode=mode, check=check)
        if mode != 'human':
            self.artifact()
            self.evidence()
        if mode != 'objective':
            self.accept()
        if risk != 'low':
            self.review()
        self.store.work_transition('W','review')

    def test_goal_empty_criteria_rejected(self):
        with self.assertRaises(WorkflowError): self.store.goal_create({**goal('X'), 'success_criteria': []})

    def test_duplicate_goal_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError): self.store.goal_create(goal())

    def test_work_requires_objective_validator(self):
        data = work(); del data['criteria'][0]['validation']
        with self.assertRaises(WorkflowError): self.store.work_create(data)

    def test_duplicate_criterion_rejected(self):
        data = work(); data['criteria'].append(dict(data['criteria'][0]))
        with self.assertRaises(WorkflowError): self.store.work_create(data)

    def test_dependency_unfinished(self):
        self.store.work_create(work('P'))
        self.store.work_create(work('C', deps=('P',)))
        with self.assertRaises(WorkflowError): self.store.work_claim('C','owner')

    def test_dependency_unknown_rejected(self):
        with self.assertRaises(WorkflowError): self.store.work_create(work('C', deps=('not-here',)))

    def test_self_dependency_rejected(self):
        with self.assertRaises(WorkflowError): self.store.work_create(work('C', deps=('C',)))

    def test_distinct_owner_enforced(self):
        self.task()
        with self.assertRaises(WorkflowError): self.store.work_claim('W','other')

    def test_claim_starts_running(self):
        self.task()
        self.assertEqual(self.store.row('work','W')['state'], 'running')

    def test_review_before_finish(self):
        self.task()
        with self.assertRaises(WorkflowError): self.store.finish('W')

    def test_gate_blocks_declared_pass(self):
        self.task(risk='low')
        self.store.evidence_add({'evidence_id':'E','work_id':'W','criterion_id':'C','origin':'declared','outcome':'PASS','method':'claim','summary':'declared only'})
        self.store.work_transition('W','review')
        self.assertFalse(self.store.gate('W')['ok'])

    def test_gate_requires_review(self):
        self.task()
        self.artifact(); self.evidence(); self.store.work_transition('W','review')
        self.assertFalse(self.store.gate('W')['ok'])

    def test_gate_approved_and_finish(self):
        self.ready()
        self.assertTrue(self.store.gate('W')['ok'])
        self.assertEqual(self.store.finish('W')['state'], 'completed')
        self.assertTrue(self.store.audit_verify()['ok'])

    def test_goal_close_requires_complete(self):
        self.task()
        with self.assertRaises(WorkflowError): self.store.goal_close('G')

    def test_goal_close_after_finish(self):
        self.ready(); self.store.finish('W')
        self.assertEqual(self.store.goal_close('G')['state'], 'completed')

    def test_terminal_cannot_reopen(self):
        self.ready(); self.store.finish('W')
        with self.assertRaises(WorkflowError): self.store.work_transition('W','running')

    def test_human_decision_required(self):
        self.task(risk='low',mode='human')
        self.store.work_transition('W','review')
        self.assertFalse(self.store.gate('W')['ok'])
        self.accept()
        self.assertTrue(self.store.gate('W')['ok'])

    def test_owner_cannot_accept(self):
        self.task(risk='low',mode='human')
        with self.assertRaises(WorkflowError): self.accept(name='owner')

    def test_hybrid_requires_both(self):
        self.task(risk='low',mode='hybrid')
        self.artifact(); self.evidence()
        self.store.work_transition('W','review')
        self.assertFalse(self.store.gate('W')['ok'])
        self.accept()
        self.assertTrue(self.store.gate('W')['ok'])

    def test_latest_rejection_blocks(self):
        self.ready(mode='human')
        self.accept(verdict='reject',id='D2')
        self.assertFalse(self.store.gate('W')['ok'])
        self.accept(verdict='accept',id='D3')
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(id='R2')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_high_requires_two_reviewers(self):
        self.ready(risk='high')
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(name='second',id='R2')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_reviewer_cannot_be_owner(self):
        self.task()
        with self.assertRaises(WorkflowError): self.review(name='owner')

    def test_reject_review_requires_followup(self):
        self.ready()
        self.review(verdict='reject', id='R2')
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(verdict='approve', id='R3')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_later_evidence_requires_re_review(self):
        self.ready()
        self.evidence(id='E2', outcome='PASS')
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(id='R2')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_later_decision_requires_re_review(self):
        self.ready(mode='human')
        self.accept(id='D2',verdict='accept')
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(id='R2')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_latest_fail_supersedes_pass(self):
        self.ready()
        self.evidence(id='E2',outcome='FAIL')
        self.assertFalse(self.store.gate('W')['ok'])

    def test_changed_artifact_invalidates_pass(self):
        self.ready()
        (self.root/'result.json').write_text('{"passed": false}')
        self.assertFalse(self.store.gate('W')['ok'])
        self.assertTrue(self.store.resume('W')['artifact_issues'])

    def test_boolean_type_mismatch(self):
        self.task(risk='low'); self.artifact(content='{"passed": "true"}')
        self.evidence(); self.store.work_transition('W','review')
        self.assertFalse(self.store.gate('W')['ok'])

    def test_sha256_validation(self):
        from hashlib import sha256
        content='abc'; h=sha256(content.encode()).hexdigest()
        self.ready(risk='low',check={'kind':'sha256_equals','expected':h})
        # The ready() artifact JSON content does not match 'abc' expected above
        self.assertFalse(self.store.gate('W')['ok'])

    def test_size_validation(self):
        self.ready(risk='low', check={'kind':'size_range','min_bytes':10,'max_bytes':100})
        self.assertTrue(self.store.gate('W')['ok'])

    def test_text_validator(self):
        self.ready(risk='low', check={'kind':'text_contains','needle':'passed'})
        self.assertTrue(self.store.gate('W')['ok'])

    def test_path_escape_rejected(self):
        self.task()
        with self.assertRaises(WorkflowError):
            self.store.artifact_add({'artifact_id':'OUT','work_id':'W','kind':'local','path':'../outside','media_type':'text/plain'})

    def test_symlink_escape_rejected(self):
        self.task()
        target = Path(self.tmp.name).parent / f'upaw-outside-{os.getpid()}.txt'
        target.write_text('test')
        try:
            (self.root/'link.txt').symlink_to(target)
            with self.assertRaises(WorkflowError):
                self.store.artifact_add({'artifact_id':'A','work_id':'W','kind':'local','path':'link.txt','media_type':'text/plain'})
        finally:
            target.unlink()

    def test_external_uri_records_without_verification(self):
        self.task()
        self.store.artifact_add({'artifact_id':'URL','work_id':'W','kind':'external','uri':'https://example.org/file','media_type':'text/plain'})
        self.assertFalse(self.store.artifact_check(self.store.row('artifacts','URL'))['ok'])

    def test_action_idempotency(self):
        self.task()
        data={'action_id':'ACT','work_id':'W','idempotency_key':'once','description':'an external action','risk':'standard'}
        self.assertFalse(self.store.action_register(data).get('already_registered',False))
        self.assertTrue(self.store.action_register(data)['already_registered'])
        with self.assertRaises(WorkflowError): self.store.action_register({**data,'action_id':'different'})

    def test_action_in_flight_blocks(self):
        self.ready()
        self.store.action_register({'action_id':'ACT','work_id':'W','idempotency_key':'once','description':'an external action','risk':'standard'})
        self.store.action_transition('ACT','in_flight','dispatch recorded')
        self.assertFalse(self.store.gate('W')['ok'])
        self.assertTrue(self.store.resume('W')['actions_needing_reconciliation'])

    def test_uncertain_cannot_blind_retry(self):
        self.task()
        self.store.action_register({'action_id':'ACT','work_id':'W','idempotency_key':'once','description':'an external action','risk':'standard'})
        self.store.action_transition('ACT','in_flight','sent')
        self.store.action_transition('ACT','uncertain','timeout')
        with self.assertRaises(WorkflowError): self.store.action_transition('ACT','in_flight','retry')

    def test_action_confirmed_allows_gate(self):
        self.ready()
        self.store.action_register({'action_id':'ACT','work_id':'W','idempotency_key':'once','description':'an external action','risk':'standard'})
        self.store.action_transition('ACT','in_flight','sent')
        self.store.action_transition('ACT','confirmed','actually observed result')
        # v4: adding an action after review changes the acceptance snapshot.
        self.assertFalse(self.store.gate('W')['ok'])
        self.review(id='R-after-action')
        self.assertTrue(self.store.gate('W')['ok'])

    def test_checkpoint_recovery(self):
        self.task()
        self.store.checkpoint({'checkpoint_id':'CP','work_id':'W','summary':'Worked on it','next_steps':['Check outstanding state']})
        self.assertTrue(self.store.resume('W')['ok'])

    def test_no_checkpoint_is_blocker(self):
        self.task()
        self.assertFalse(self.store.resume('W')['ok'])

    def test_audit_immutable_trigger(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.conn.execute("UPDATE events SET kind='tamper' WHERE seq=1")
        self.assertTrue(self.store.audit_verify()['ok'])

    def test_candidate_snapshot(self):
        (self.root/'candidate.md').write_text('safe proposal')
        result=self.store.candidate_propose({'candidate_id':'CAN','purpose':'bounded change','path':'candidate.md'})
        self.assertEqual(result['status'],'proposed')
        (self.root/'candidate.md').write_text('changed later')
        self.assertTrue(self.store.candidate_inspect('CAN')['snapshot_integrity'])

    def test_candidate_outside_workspace_blocked(self):
        with self.assertRaises(WorkflowError):
            self.store.candidate_propose({'candidate_id':'CAN','purpose':'change','path':'../outside.md'})

    def test_skill_catalog_every_layer(self):
        layers={s['layer'] for s in catalog()['skills']}
        self.assertEqual(layers, {'S0','S1','S2','S3','S4','S5','S6'})

    def test_skill_composition_loads_accepted_dependencies(self):
        ids=[s['id'] for s in resolve(['media','science'])['skills']]
        self.assertEqual(ids[0], 'constitution')
        self.assertEqual(len(ids),len(set(ids)))
        self.assertIn('media-production', ids)
        self.assertIn('scientific-research', ids)


if __name__ == '__main__':
    unittest.main()
