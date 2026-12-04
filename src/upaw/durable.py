"""UPAW optional single-host durable execution extension.

Runtime schema 1 is an opt-in additive extension to core state schema 2.
No automatic remote dispatch or privilege escalation. Command execution is an
explicit operator opt-in and MUST NOT be treated as a sandbox/host permission.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import subprocess
import time
import uuid

from .adapters import (Operation, EffectReceipt, HostUnavailable, require_host_policy)
from .core import Store, WorkflowError, canonical, digest, file_digest, now, object_digest, require, safe_local, slug_id

EXTENSION = """
CREATE TABLE IF NOT EXISTS runtime_jobs (
  id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(id),
  kind TEXT NOT NULL, spec TEXT NOT NULL, state TEXT NOT NULL,
  owner TEXT, epoch INTEGER NOT NULL DEFAULT 0, lease_until REAL,
  attempts INTEGER NOT NULL DEFAULT 0, max_attempts INTEGER NOT NULL,
  result TEXT, error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS runtime_jobs_pick ON runtime_jobs(state, created_at);
CREATE TABLE IF NOT EXISTS runtime_effects (
  id TEXT PRIMARY KEY, idem_key TEXT UNIQUE NOT NULL,
  task_ref TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL,
  receipt TEXT, error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
"""


def runtime_init(s: Store):
    with s.tx():
        for sql in EXTENSION.split(';'):
            if sql.strip(): s.conn.execute(sql)
        s.conn.execute("INSERT OR IGNORE INTO meta(key,val) VALUES('runtime_schema','1')")
        require(s.conn.execute("SELECT val FROM meta WHERE key='runtime_schema'").fetchone()[0] == '1',
                'Unsupported optional runtime schema')
        s.event('runtime.initialized', 'runtime', {'runtime_schema': 1})
    return {'ok': True, 'runtime_schema': 1, 'core_schema': 2, 'note': 'No jobs or effects automatically executed'}


def ensure_runtime(s):
    meta = s.conn.execute("SELECT val FROM meta WHERE key='runtime_schema'").fetchone()
    require(meta is not None and meta[0] == '1', 'Optional runtime not initialized; run durable-init explicitly')


def _job_dict(r):
    d = dict(r)
    d['spec'] = json.loads(d['spec'])
    if d['result'] is not None: d['result'] = json.loads(d['result'])
    return d


def submit_job(s: Store, data: dict):
    ensure_runtime(s)
    jid, tid = slug_id(data, 'job_id'), slug_id(data, 'task_id')
    require(s.row('tasks', tid)['state'] not in ('completed','cancelled'), 'Cannot attach job to terminal task')
    kind = data.get('kind')
    require(kind in ('file-sha256', 'local-command'), 'Unknown job kind')
    attempts = data.get('max_attempts', 2)
    require(type(attempts) is int and 1 <= attempts <= 10, 'max_attempts must be 1..10')
    spec = {'kind': kind}
    if kind == 'file-sha256':
        p = data.get('path')
        require(isinstance(p, str) and 0 < len(p) <= 1024, 'Relative file path required')
        safe_local(s.root, p)
        spec['path'] = p
        expected = data.get('expected_sha256')
        if expected is not None:
            require(isinstance(expected, str) and len(expected) == 64 and all(c in '0123456789abcdef' for c in expected), 'Invalid expected SHA-256')
            spec['expected_sha256'] = expected
    else:
        argv = data.get('argv')
        require(isinstance(argv, list) and 1 <= len(argv) <= 40 and all(isinstance(x,str) and 0 < len(x) <= 1024 and '\x00' not in x for x in argv), 'Command argv required (no shell expansion)')
        require(sum(len(x) for x in argv) <= 4096, 'Command arguments too long')
        seconds = data.get('timeout_seconds', 60)
        require(type(seconds) is int and 1 <= seconds <= 600, 'timeout_seconds must be 1..600')
        spec.update({'argv':argv, 'timeout_seconds':seconds})
    ts = now()
    with s.tx():
        require(s.row('tasks', tid)['state'] not in ('completed','cancelled'), 'Cannot attach job to terminal task')
        s.conn.execute('INSERT INTO runtime_jobs(id,task_id,kind,spec,state,max_attempts,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)',
                       (jid,tid,kind,canonical(spec),'queued',attempts,ts,ts))
        s.event('runtime.job.submitted',jid,{'task_id':tid,'spec_sha256':object_digest(spec),'kind':kind})
    return {'ok':True,'job_id':jid,'task_id':tid,'state':'queued','command_opt_in_required':kind=='local-command'}


def show_job(s, jid):
    ensure_runtime(s)
    r = s.conn.execute('SELECT * FROM runtime_jobs WHERE id=?',(jid,)).fetchone()
    require(r is not None, 'Unknown runtime job')
    return {'ok':True,'job':_job_dict(r)}


def list_jobs(s):
    ensure_runtime(s)
    return {'ok':True,'jobs':[_job_dict(x) for x in s.conn.execute('SELECT * FROM runtime_jobs ORDER BY created_at,id')]}


def _expire(s):
    """Call *within* write transaction. Never replay ambiguous command effects."""
    rows = s.conn.execute("SELECT * FROM runtime_jobs WHERE state='leased' AND lease_until<=?",(time.time(),)).fetchall()
    for r in rows:
        target = 'queued' if r['kind'] == 'file-sha256' and r['attempts'] < r['max_attempts'] else ('failed' if r['kind']=='file-sha256' else 'uncertain')
        s.conn.execute('UPDATE runtime_jobs SET state=?,owner=NULL,lease_until=NULL,error=?,updated_at=? WHERE id=?',
                       (target,'Lease expired; read-only operation may be retried' if target=='queued' else 'Lease expired: operator reconciliation required',now(),r['id']))
        s.event('runtime.job.expired',r['id'],{'from':'leased','to':target,'epoch':r['epoch']})


def claim_job(s, owner, *, allow_commands=False, ttl_seconds=900, job_id=None):
    ensure_runtime(s)
    require(isinstance(owner,str) and 1 <= len(owner) <= 100 and all(c.isascii() and (c.isalnum() or c in '._-') for c in owner),'Invalid owner')
    require(type(ttl_seconds) is int and 1 <= ttl_seconds <= 3600,'Invalid lease TTL')
    require(type(allow_commands) is bool, 'Command opt-in must be a boolean')
    require(job_id is None or (isinstance(job_id, str) and 1 <= len(job_id) <= 100), 'Invalid job ID')
    require(not allow_commands or job_id is not None,
            'Select one exact job ID before claiming local-command work')
    with s.tx():
        _expire(s)
        cancelled = s.conn.execute("SELECT j.id FROM runtime_jobs j JOIN tasks t ON t.id=j.task_id WHERE j.state='queued' AND t.state IN ('completed','cancelled')").fetchall()
        for stopped in cancelled:
            s.conn.execute("UPDATE runtime_jobs SET state='cancelled',error=?,updated_at=? WHERE id=? AND state='queued'",
                           ('Parent task is terminal; job was not executed', now(), stopped['id']))
            s.event('runtime.job.cancelled', stopped['id'], {'reason':'Parent task is terminal; no execution'})
        row = s.conn.execute("SELECT j.* FROM runtime_jobs j JOIN tasks t ON t.id=j.task_id WHERE j.state='queued' AND t.state NOT IN ('completed','cancelled') AND (?=1 OR j.kind='file-sha256') AND (? IS NULL OR j.id=?) ORDER BY j.created_at,j.id LIMIT 1",
                             (int(allow_commands),job_id,job_id)).fetchone()
        if row is None: return {'ok':True,'claimed':False,'note':'No eligible job; commands require operator execution opt-in'}
        if row['attempts'] >= row['max_attempts']:
            s.conn.execute('UPDATE runtime_jobs SET state=?,updated_at=? WHERE id=?',('failed',now(),row['id']))
            s.event('runtime.job.failed',row['id'],{'reason':'Maximum attempts exceeded'})
            return {'ok':True,'claimed':False,'note':'Maximum attempts exceeded for queued job'}
        epoch = row['epoch']+1
        deadline = time.time()+ttl_seconds
        s.conn.execute("UPDATE runtime_jobs SET state='leased',owner=?,epoch=?,lease_until=?,attempts=attempts+1,updated_at=? WHERE id=? AND state='queued'",
                       (owner,epoch,deadline,now(),row['id']))
        s.event('runtime.job.claimed',row['id'],{'owner':owner,'epoch':epoch,'attempt':row['attempts']+1})
    return {'ok':True,'claimed':True,'job':{**_job_dict(row),'owner':owner,'epoch':epoch,'lease_until':deadline,'state':'leased','attempts':row['attempts']+1}}


def heartbeat(s, jid, owner, epoch, ttl_seconds=900):
    ensure_runtime(s)
    require(type(epoch) is int and epoch > 0, 'Valid epoch required')
    require(type(ttl_seconds) is int and 1 <= ttl_seconds <= 3600, 'Invalid heartbeat TTL')
    with s.tx():
        c=s.conn.execute("UPDATE runtime_jobs SET lease_until=?,updated_at=? WHERE id=? AND state='leased' AND owner=? AND epoch=? AND lease_until>?",
                         (time.time()+ttl_seconds,now(),jid,owner,epoch,time.time()))
        require(c.rowcount == 1,'Lease missing, expired or owned by another worker')
        s.event('runtime.job.heartbeat',jid,{'owner':owner,'epoch':epoch})
    return {'ok':True,'job_id':jid,'epoch':epoch}


def finish_claim(s, jid, owner, epoch, state, payload):
    ensure_runtime(s)
    require(state in ('checked','awaiting_review','failed','uncertain'),'Invalid result state')
    require(type(epoch) is int and epoch > 0,'Valid epoch required')
    require(isinstance(payload, dict), 'Job result must be an object')
    with s.tx():
        job = s.conn.execute('SELECT kind FROM runtime_jobs WHERE id=?', (jid,)).fetchone()
        require(job is not None, 'Unknown runtime job')
        require(state != 'checked' or job['kind'] == 'file-sha256',
                'Only read-only file checks can produce checked state')
        require(state != 'awaiting_review' or job['kind'] == 'local-command',
                'Only command execution can produce awaiting_review state')
        c = s.conn.execute("UPDATE runtime_jobs SET state=?,owner=NULL,lease_until=NULL,result=?,error=?,updated_at=? WHERE id=? AND state='leased' AND owner=? AND epoch=? AND lease_until>?",
                           (state,canonical(payload) if state in ('checked','awaiting_review') else None,
                            str(payload.get('error',''))[:300] if state in ('failed','uncertain') else None,
                            now(),jid,owner,epoch,time.time()))
        require(c.rowcount==1,'Stale or expired worker cannot commit outcome')
        s.event('runtime.job.result',jid,{'state':state,'owner':owner,'epoch':epoch,'result_digest':object_digest(payload)})
    return {'ok':state in ('checked','awaiting_review'),'job_id':jid,'state':state,'result':payload}


def run_once(s, *, owner='local-operator', allow_commands=False, job_id=None):
    """Execute one eligible job. Local commands require an explicit job ID and non-sandboxed opt-in."""
    ensure_runtime(s)
    if allow_commands and job_id is None:
        return {'ok':True,'claimed':False,
                'note':'Local commands remain queued; inspect one with job-show, then select its exact ID with --job-id and --allow-local-commands'}
    claim=claim_job(s,owner,allow_commands=allow_commands and job_id is not None,
                    ttl_seconds=900,job_id=job_id)
    if not claim['claimed']:return claim
    job=claim['job'];spec=job['spec'];jid=job['id'];epoch=job['epoch']
    # Cancellation after claim but before execution is still actionable. Once a
    # process or remote dispatch has started, cancellation cannot undo its effects.
    with s.tx():
        if s.row('tasks', job['task_id'])['state'] in ('completed','cancelled'):
            c = s.conn.execute("UPDATE runtime_jobs SET state='cancelled',owner=NULL,lease_until=NULL,error=?,updated_at=? WHERE id=? AND state='leased' AND owner=? AND epoch=?",
                               ('Parent task became terminal before execution', now(), jid, owner, epoch))
            require(c.rowcount == 1, 'Job lease changed before cancellation')
            s.event('runtime.job.cancelled', jid, {'reason':'Parent task became terminal before execution'})
            return {'ok':False,'job_id':jid,'state':'cancelled','note':'No command executed'}
    try:
        if job['kind']=='file-sha256':
            path=safe_local(s.root,spec['path'])
            h,size=file_digest(path)
            match = spec.get('expected_sha256') is None or spec['expected_sha256']==h
            state='checked' if match else 'failed'
            payload={'path':spec['path'],'sha256':h,'bytes':size,'matches_expected':match}
            if not match:payload['error']='Digest mismatch'
        else:
            require(allow_commands,'Operator must explicitly opt into local command execution')
            # shell=False is not a sandbox; the caller's OS identity still controls permissions.
            # No arbitrary per-job environment overrides; no shell parsing.
            env={k:os.environ[k] for k in ('PATH','SYSTEMROOT','WINDIR','TMPDIR','TEMP','LANG','LC_ALL') if k in os.environ}
            result=subprocess.run(spec['argv'], cwd=s.root, env=env, shell=False, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  timeout=spec['timeout_seconds'], check=False)
            payload={'returncode':result.returncode,
                     'note':'stdout and stderr were discarded; independently verify acceptance'}
            state='awaiting_review' if result.returncode==0 else 'failed'
            if result.returncode:payload['error']=f'Command exit code {result.returncode}'
    except subprocess.TimeoutExpired:
        state='uncertain';payload={'error':'Command timed out: process effects may have occurred; reconcile before retry'}
    except Exception as exc:
        state='uncertain' if job['kind']=='local-command' else 'failed'
        payload={'error':f'{type(exc).__name__}: {str(exc)[:160]}'}
    return finish_claim(s,jid,owner,epoch,state,payload)


def prepare_effect(s, data):
    ensure_runtime(s)
    eid,task_ref=slug_id(data,'effect_id'),slug_id(data,'task_ref')
    key=slug_id(data,'idempotency_key')
    required=('principal_ref','action','resource','arguments_digest','risk')
    require(all(isinstance(data.get(k),str) and 1 <= len(data[k]) <= 300 for k in required),'Missing effect operation parameters')
    require(data['risk'] in ('low','standard','high','critical','unknown'),'Invalid risk')
    require(len(data['arguments_digest'])==64 and all(c in '0123456789abcdef' for c in data['arguments_digest']), 'arguments_digest must be SHA-256')
    body={k:data[k] for k in required};body['task_ref']=task_ref
    with s.tx():
        _, parent = s.effect_parent(task_ref)
        require(parent['state'] not in ('completed','cancelled'), 'Cannot attach effect to terminal Task or Work')
        s.conn.execute('INSERT INTO runtime_effects(id,idem_key,task_ref,body,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)',
                       (eid,key,task_ref,canonical(body),'prepared',now(),now()))
        s.event('runtime.effect.prepared',eid,{'task_ref':task_ref,'idempotency_key_digest':digest(key.encode()),'operation_digest':object_digest(body)})
    return {'ok':True,'effect_id':eid,'status':'prepared','note':'No dispatch; external actions require authenticated host integration'}


def show_effect(s,eid):
    ensure_runtime(s)
    r=s.conn.execute('SELECT * FROM runtime_effects WHERE id=?',(eid,)).fetchone()
    require(r is not None,'Unknown effect')
    d=dict(r);d['body']=json.loads(d['body']);d['receipt']=json.loads(d['receipt']) if d['receipt'] else None
    return {'ok':True,'effect':d}


def _valid_receipt(operation, receipt):
    require(isinstance(receipt,EffectReceipt),'Host must return typed effect receipt')
    require(all(isinstance(value, str) and value.strip() for value in asdict(receipt).values()),
            'Receipt missing typed provider evidence')
    require(receipt.operation_digest==operation.arguments_digest,'Receipt operation digest mismatch')


def dispatch_effect(s, eid, *, policy, executor, verifier):
    """Host-only API: no CLI dispatch. Pre-dispatch is durable; unknown result never replayed."""
    ensure_runtime(s)
    require(policy is not None and executor is not None and verifier is not None,'Trusted host policy, executor and verifier required')
    effect=show_effect(s,eid)['effect']
    require(effect['status']=='prepared','Effect already dispatched or unresolved; automatic replay denied')
    op=Operation(**effect['body'])
    _, parent = s.effect_parent(op.task_ref)
    require(parent['state'] not in ('completed','cancelled'), 'Cannot dispatch effect for terminal Task or Work')
    authority=require_host_policy(policy,op)
    require(authority.scope_digest==object_digest(asdict(op)),'Host approval not bound to the exact operation')
    expiration = None
    if authority.expires_at is not None:
        try:
            expiration=datetime.fromisoformat(authority.expires_at.replace('Z','+00:00'))
            require(expiration.tzinfo is not None and expiration>datetime.now(timezone.utc),'Expired or timezone-naive approval')
        except ValueError as e:raise WorkflowError(f'Invalid approval expiry: {e}') from e
    with s.tx():
        _, parent = s.effect_parent(op.task_ref)
        require(parent['state'] not in ('completed','cancelled'), 'Parent became terminal before effect dispatch')
        if expiration is not None:
            require(expiration > datetime.now(timezone.utc), 'Approval expired while waiting to dispatch')
        c=s.conn.execute("UPDATE runtime_effects SET status='dispatched',updated_at=? WHERE id=? AND status='prepared'",(now(),eid))
        require(c.rowcount==1,'Effect has already been dispatched')
        s.event('runtime.effect.dispatched',eid,{'policy_version':authority.policy_version,'scope_digest':authority.scope_digest})
    try:
        receipt=executor.dispatch(op,effect['idem_key'],authority)
        _valid_receipt(op,receipt)
        if verifier.verify(op,receipt) is not True: raise HostUnavailable('Independent host receipt verification failed')
    except Exception as exc:
        with s.tx():
            s.conn.execute("UPDATE runtime_effects SET status='uncertain',error=?,updated_at=? WHERE id=? AND status='dispatched'",
                           (f'{type(exc).__name__}: outcome unknown'[:200],now(),eid))
            s.event('runtime.effect.uncertain',eid,{'reason':'Dispatch/receipt verification failed; reconcile with provider before further action'})
        return {'ok':False,'effect_id':eid,'status':'uncertain','note':'External provider reconciliation required; no retry performed'}
    with s.tx():
        c=s.conn.execute("UPDATE runtime_effects SET status='verified',receipt=?,updated_at=? WHERE id=? AND status='dispatched'",
                         (canonical(asdict(receipt)),now(),eid))
        require(c.rowcount==1,'Effect state changed while dispatching')
        s.event('runtime.effect.verified',eid,{'provider':receipt.provider,'operation_id':receipt.provider_operation_id,'receipt_digest':object_digest(asdict(receipt))})
    return {'ok':True,'effect_id':eid,'status':'verified','receipt':asdict(receipt)}



def reconcile_effect(s, eid, receipt, *, verifier):
    """Host-only receipt reconciliation. Never dispatch or assume missing means not done.

    A Host verifier must independently validate the provider receipt. CLI has
    no manual 'mark verified' shortcut because local text is not host evidence.
    """
    ensure_runtime(s)
    require(verifier is not None, 'Independent trusted verifier required')
    effect=show_effect(s,eid)['effect']
    require(effect['status'] in ('uncertain','dispatched'), 'Only unknown/dispatched effects may be reconciled')
    op=Operation(**effect['body'])
    s.effect_parent(op.task_ref)  # Terminal work may still need reconciliation; ambiguous identity may not.
    _valid_receipt(op,receipt)
    require(verifier.verify(op,receipt) is True,'External receipt not independently verified')
    with s.tx():
        c=s.conn.execute("UPDATE runtime_effects SET status='verified',receipt=?,error=NULL,updated_at=? WHERE id=? AND status IN ('uncertain','dispatched')",
                         (canonical(asdict(receipt)),now(),eid))
        require(c.rowcount==1,'Effect changed during reconciliation')
        s.event('runtime.effect.reconciled',eid,{'provider':receipt.provider,'operation_id':receipt.provider_operation_id,'receipt_digest':object_digest(asdict(receipt))})
    return {'ok':True,'effect_id':eid,'status':'verified','note':'Verified receipt; no new dispatch performed'}


def capsule(s, tid):
    """Read-only, structured task handoff: not a credential or a permission grant."""
    from .v4 import task_resume
    ensure_runtime(s)
    task=task_resume(s,tid)
    jobs=[_job_dict(r) for r in s.conn.execute('SELECT * FROM runtime_jobs WHERE task_id=? ORDER BY created_at',(tid,))]
    effects=[]
    for r in s.conn.execute('SELECT id,idem_key,status,body,receipt FROM runtime_effects WHERE task_ref=? ORDER BY created_at',(tid,)):
        effects.append({'id':r['id'],'status':r['status'],'operation_digest':object_digest(json.loads(r['body'])),
                        'has_receipt':r['receipt'] is not None})
    blockers=list(task['blockers'])
    for job in jobs:
        if job['state'] in ('leased','uncertain','awaiting_review','failed'):
            blockers.append(f"Job {job['id']} is {job['state']}; inspect outcome")
    for effect in effects:
        if effect['status']!='verified':blockers.append(f"Effect {effect['id']} is {effect['status']}; validate external state")
    return {'ok':not bool(blockers),'capsule_schema':'1.0','generated_at':now(),'task_id':tid,'workspace_origin':str(s.root),
            'task':task['task'],'checkpoint':task['checkpoint'],
            'jobs':[{'job_id':j['id'],'state':j['state'],'epoch':j['epoch'],'attempts':j['attempts'],
                     'kind':j['kind'],'spec_digest':object_digest(j['spec'])} for j in jobs],
            'effects':effects,'blockers':blockers,'authority':'Not transferable; new host must re-authorize each effect',
            'audit':s.audit_verify()}
