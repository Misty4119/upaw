"""v4 adaptive mode, state invariants, lightweight task and migration regression."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from upaw.core import Store, WorkflowError, init
from upaw.routing import choose, RouteError, TIERS, PATTERNS
from upaw.v4 import task_create, task_show, task_replan, task_transition, task_checkpoint, task_resume, migrate_v3


def goal(): return {'goal_id':'G', 'title':'Goal', 'objective':'Do work','success_criteria':['done']}
def work(risk='low', mode='human', wid='W'):
    c={'id':'C','description':'accepted','mode':mode}
    if mode=='objective': c['validation']={'kind':'text_contains','needle':'DONE'}
    return {'work_id':wid,'goal_id':'G','title':'Item','risk':risk,'criteria':[c]}
def task(signals=None):
    return {'task_id':'T','title':'Tiny job','objective':'Perform a bounded check','done_when':['Checked'],
            'signals': signals or {'steps':1,'risk':'low','pattern':'patch'}}

def decision():
    return {'decision_id':'D','work_id':'W','criterion_id':'C','actor':'human-declared','reason':'saw content','verdict':'accept'}

class RouterV4(unittest.TestCase):
    def test_five_tiers(self):
        samples = [
            {'steps':1,'risk':'low'},
            {'steps':2,'dependencies':1,'risk':'low','uncertainty':1},
            {'steps':8,'dependencies':2,'external_systems':1,'uncertainty':1,'risk':'standard'},
            {'steps':10,'dependencies':2,'external_systems':2,'uncertainty':2,'verification_demand':1,'risk':'standard'},
            {'steps':30,'dependencies':3,'spans_sessions':True,'external_systems':3,'uncertainty':3,'independent_subtasks':5,'verification_demand':2,'risk':'low'}]
        self.assertEqual([choose(s).effective_tier for s in samples],list(TIERS))
    def test_all_patterns(self):
        for p in PATTERNS: self.assertEqual(choose({'risk':'low','pattern':p}).pattern,p)
    def test_tiny_critical_side_effect_blocked(self):
        r=choose({'risk':'critical','external_side_effect':True,'scope_authorized':True})
        self.assertEqual(r.effective_tier,'lite')
        self.assertEqual(r.execution,'blocked-needs-host-enforced-permission')
        self.assertFalse(r.host_authorized)
    def test_unknown_read_only_remains_direct(self):
        r=choose({})
        self.assertEqual(r.effective_tier,'direct')
        self.assertEqual(r.risk_guard,'read-only-until-classified')
    def test_no_checkpoint_without_permission(self):
        self.assertEqual(choose({'risk':'low','spans_sessions':True}).durability,'proposed-needs-workspace-permission')
    def test_pinned_cannot_lower_risk_floor(self):
        r=choose({'risk':'high','external_side_effect':True,'router_mode':'pinned','requested_tier':'direct'})
        self.assertEqual(r.effective_tier,'lite')
    def test_hysteresis(self):
        self.assertEqual(choose({'risk':'low'}, previous='deep').effective_tier,'deep')
        self.assertEqual(choose({'risk':'low'}, previous='deep',safe_boundary=True,stable_checkpoints=2).effective_tier,'direct')
        self.assertEqual(choose({'risk':'low','steps':30,'dependencies':2,'spans_sessions':True,'uncertainty':2,'external_systems':1},previous='lite').effective_tier,'deep')
    def test_reject_invalid_types_and_dimensions(self):
        for v in ({'steps':True},{'risk':'other'},{'pattern':'unsafe'},{'router_mode':'pinned'},
                  {'scope_authorized':'yes'},{'uncertainty':5},{'requested_tier':'god'}):
            with self.subTest(v=v), self.assertRaises(RouteError): choose(v)

class EngineV4(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        init(self.root)
        self.s=Store(self.root)
    def tearDown(self):
        self.s.close(); self.tmp.cleanup()
    def test_schema_v2_and_read_only(self):
        self.assertEqual(self.s.conn.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()[0], '2')
        ro=Store(self.root, read_only=True)
        self.assertTrue(ro.audit_verify()['ok'])
        with self.assertRaises(WorkflowError): ro.goal_create(goal())
        ro.close()
    def test_completed_goal_cannot_get_work(self):
        self.s.goal_create(goal()); self.s.work_create(work())
        self.s.work_claim('W','agent'); self.s.decision_add(decision()); self.s.work_transition('W','review')
        self.s.finish('W'); self.s.goal_close('G')
        with self.assertRaises(WorkflowError): self.s.work_create(work(wid='W2'))
    def test_human_acceptance_invalidated_by_artifact(self):
        self.s.goal_create(goal());self.s.work_create(work())
        self.s.work_claim('W','agent');self.s.decision_add(decision());self.s.work_transition('W','review')
        self.assertTrue(self.s.gate('W')['ok'])
        (self.root/'new.txt').write_text('new result')
        self.s.artifact_add({'artifact_id':'A','work_id':'W','kind':'local','media_type':'text/plain','path':'new.txt'})
        self.assertFalse(self.s.gate('W')['ok'])
        self.s.decision_add({**decision(),'decision_id':'D2'})
        self.assertTrue(self.s.gate('W')['ok'])
        (self.root/'new.txt').write_text('changed again')
        self.assertFalse(self.s.gate('W')['ok'])
    def test_critical_action_escalates_risk_and_is_not_attested(self):
        self.s.goal_create(goal());self.s.work_create(work())
        self.s.work_claim('W','agent');self.s.decision_add(decision())
        self.s.action_register({'action_id':'A','work_id':'W','idempotency_key':'K','description':'critical external op','risk':'critical'})
        self.s.action_transition('A','in_flight','declared')
        self.s.action_transition('A','confirmed','self-declared')
        self.s.work_transition('W','review')
        g=self.s.gate('W')
        self.assertEqual(g['effective_risk'],'critical')
        self.assertFalse(g['ok'])
        self.assertTrue(any('self-declared' in b for b in g['blockers']))
    def test_post_review_action_invalidates_review(self):
        self.s.goal_create(goal());self.s.work_create(work(risk='standard'))
        self.s.work_claim('W','agent');self.s.decision_add(decision());self.s.review_add({'review_id':'R','work_id':'W','reviewer':'independent','verdict':'approve','lens':'quality','summary':'review'})
        self.s.work_transition('W','review');self.assertTrue(self.s.gate('W')['ok'])
        self.s.action_register({'action_id':'A','work_id':'W','idempotency_key':'K','description':'external','risk':'standard'})
        self.s.action_transition('A','in_flight','declared');self.s.action_transition('A','confirmed','declared')
        self.assertFalse(self.s.gate('W')['ok'])
    def test_tiny_task_lifecycle(self):
        created=task_create(self.s,task())
        self.assertEqual(created['route']['effective_tier'],'direct')
        task_transition(self.s,'T','running')
        task_checkpoint(self.s,{'checkpoint_id':'CP1','task_id':'T','summary':'step done','next_steps':['verify']})
        self.assertTrue(task_resume(self.s,'T')['ok'])
        task_transition(self.s,'T','review')
        done=task_transition(self.s,'T','completed',evidence_summary='Checked diff manually')
        self.assertEqual(done['state'],'completed')
        self.assertEqual(task_show(self.s,'T')['checkpoint_count'],1)
        self.assertTrue(self.s.audit_verify()['ok'])
    def test_lightweight_external_side_effect_cannot_complete(self):
        task_create(self.s,task({'risk':'standard','external_side_effect':True}))
        task_transition(self.s,'T','running');task_transition(self.s,'T','review')
        with self.assertRaises(WorkflowError):task_transition(self.s,'T','completed',evidence_summary='declared')
    def test_checkpoint_uncertain_action_blocks_resume(self):
        task_create(self.s,task());task_checkpoint(self.s,{'checkpoint_id':'CP','task_id':'T','summary':'unknown','next_steps':['reconcile'],
                                                   'uncertain_actions':['external op unknown']})
        self.assertFalse(task_resume(self.s,'T')['ok'])
    def test_cannot_downgrade_risk_or_erase_side_effect(self):
        task_create(self.s,task({'risk':'critical','external_side_effect':True}))
        with self.assertRaises(WorkflowError):task_replan(self.s,'T',{'risk':'low','external_side_effect':False})
        with self.assertRaises(WorkflowError):task_replan(self.s,'T',{'risk':'critical','external_side_effect':False})
    def test_replan_updates_route_and_invalidates_old_checkpoint(self):
        task_create(self.s,task());task_checkpoint(self.s,{'checkpoint_id':'CP1','task_id':'T','summary':'step','next_steps':['more']})
        upgraded=task_replan(self.s,'T',{'risk':'low','steps':30,'dependencies':2,'spans_sessions':True,'uncertainty':2,'external_systems':1})
        self.assertIn(upgraded['route']['effective_tier'],('deep','program'))
        self.assertFalse(task_resume(self.s,'T')['ok'])
    def test_migration_from_schema1(self):
        self.s.close()
        db=self.root/'.upaw/state.sqlite'
        con=sqlite3.connect(db)
        for table in ('task_checkpoints','routes','tasks'):con.execute(f'DROP TABLE {table}')
        con.execute("UPDATE meta SET val='1' WHERE key='schema_version'")
        con.execute("UPDATE meta SET val='3.0.0' WHERE key='package_version'")
        con.commit();con.close()
        result=migrate_v3(self.root)
        self.assertTrue(Path(result['backup']).exists())
        snapshot=sqlite3.connect(result['backup']);self.assertEqual(snapshot.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()[0],'1');snapshot.close()
        self.s=Store(self.root)
        self.assertEqual(self.s.conn.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()[0],'2')
        with self.assertRaises(WorkflowError):migrate_v3(self.root)

if __name__=='__main__':unittest.main()

class PolicyContractV4(unittest.TestCase):
    def test_no_host_policy_fails_closed(self):
        from upaw.adapters import Operation, require_host_policy, HostUnavailable
        op=Operation('user','deploy','prod','abc','T','critical')
        with self.assertRaises(HostUnavailable): require_host_policy(None, op)
    def test_claimed_authority_without_identity_fails(self):
        from upaw.adapters import Operation, AuthorityDecision, require_host_policy, HostUnavailable
        class Fake:
            def evaluate(self, op):
                return AuthorityDecision(True,'v1','someone-else','digest',None,'alleged')
        with self.assertRaises(HostUnavailable): require_host_policy(Fake(),Operation('user','deploy','prod','abc','T','critical'))

class TerminalIntegrityV4(unittest.TestCase):
    def test_completed_work_does_not_accept_late_artifact(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);init(root);s=Store(root)
            try:
                s.goal_create(goal());s.work_create(work());s.work_claim('W','agent');s.decision_add(decision())
                s.work_transition('W','review');s.finish('W');s.goal_close('G')
                (root/'late.txt').write_text('late')
                with self.assertRaises(WorkflowError):s.artifact_add({'artifact_id':'L','work_id':'W','kind':'local','path':'late.txt','media_type':'text/plain'})
                with self.assertRaises(WorkflowError):s.action_register({'action_id':'L','work_id':'W','idempotency_key':'k','risk':'low','description':'late'})
            finally:s.close()

class ArtifactIntegrityV4(unittest.TestCase):
    def test_human_only_must_not_accept_changed_local_artifact(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);init(root);s=Store(root)
            try:
                s.goal_create(goal());s.work_create(work());s.work_claim('W','agent')
                (root/'out.txt').write_text('first')
                s.artifact_add({'artifact_id':'A','work_id':'W','kind':'local','path':'out.txt','media_type':'text/plain'})
                s.decision_add(decision());s.work_transition('W','review')
                self.assertTrue(s.gate('W')['ok'])
                (root/'out.txt').write_text('second')
                s.decision_add({**decision(),'decision_id':'D2'})
                self.assertFalse(s.gate('W')['ok'])
            finally:s.close()

class IntentV4(unittest.TestCase):
    def test_text_tiny(self):
        from upaw.intent import route_text
        r=route_text('幫我修正 README 的錯字')
        self.assertEqual(r['route']['effective_tier'],'direct')
        self.assertEqual(r['intake']['signals']['risk'],'unknown')
    def test_text_long_research(self):
        from upaw.intent import route_text
        r=route_text('請做一份複雜的長期論文研究和完整研究')
        self.assertIn(r['route']['effective_tier'],('standard','deep','program'))
        self.assertEqual(r['route']['pattern'],'research')
    def test_text_financial_side_effect_never_authorized(self):
        from upaw.intent import route_text
        r=route_text('請立即轉帳付款')
        self.assertEqual(r['route']['risk_guard'],'host-approval-required')
        self.assertEqual(r['route']['execution'],'blocked-needs-host-enforced-permission')
        self.assertFalse(r['route']['host_authorized'])
    def test_tiny_production_database_change_is_guarded(self):
        from upaw.intent import route_text
        r=route_text('請修改正式環境資料庫的某個欄位')
        self.assertEqual(r['route']['effective_tier'],'lite')
        self.assertEqual(r['route']['execution'],'blocked-needs-host-enforced-permission')
    def test_unknown_text_is_never_authorized(self):
        from upaw.intent import route_text
        r=route_text('Do something important')
        self.assertEqual(r['intake']['signals']['risk'],'unknown')
        self.assertTrue(r['intake']['needs_review'])
    def test_text_invalid(self):
        from upaw.intent import route_text
        with self.assertRaises(ValueError):route_text('')
