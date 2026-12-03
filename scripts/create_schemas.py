"""Maintain descriptive JSON schemas without third-party dependencies."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'assets'
base={"$schema":"https://json-schema.org/draft/2020-12/schema", "additionalProperties":True}
def obj(name, required, properties):
    return {**base, "title":name, "type":"object", "required":required, "properties":properties}
identifier={"type":"string","pattern":"^[A-Za-z0-9._-]{1,100}$"}
text={"type":"string","minLength":1}
string_list={"type":"array","items":text}
criterion=obj('Criterion',['id','description','mode'], {'id':identifier,'description':text,'mode':{'enum':['objective','human','hybrid']},'validation':obj('Validator',['kind'],{'kind':{'enum':['sha256_equals','size_range','text_contains','json_pointer_equals']},'expected':{},'pointer':{'type':'string'},'needle':text,'min_bytes':{'type':'integer','minimum':0},'max_bytes':{'type':'integer','minimum':0}})})
docs={
'goal':obj('GoalCreate',['goal_id','title','objective','success_criteria'],{'goal_id':identifier,'title':text,'objective':text,'success_criteria':{'type':'array','minItems':1,'items':text}}),
'work':obj('WorkCreate',['work_id','goal_id','title','risk','criteria'],{'work_id':identifier,'goal_id':identifier,'title':text,'risk':{'enum':['low','standard','high','critical']},'depends_on':{'type':'array','uniqueItems':True,'items':identifier},'criteria':{'type':'array','minItems':1,'items':criterion}}),
'artifact':obj('ArtifactAdd',['artifact_id','work_id','kind','media_type'],{'artifact_id':identifier,'work_id':identifier,'kind':{'enum':['local','external']},'media_type':text,'path':text,'uri':text,'sha256':{'type':'string'}}),
'evidence':obj('EvidenceAdd',['evidence_id','work_id','criterion_id','origin','outcome','method','summary'],{'evidence_id':identifier,'work_id':identifier,'criterion_id':identifier,'artifact_id':identifier,'origin':{'enum':['declared','local-file']},'outcome':{'enum':['PASS','FAIL','UNKNOWN']},'method':text,'summary':text}),
'review':obj('ReviewAdd',['review_id','work_id','reviewer','verdict','lens','summary'],{'review_id':identifier,'work_id':identifier,'reviewer':text,'verdict':{'enum':['approve','reject']},'lens':text,'summary':text}),
'decision':obj('DecisionAdd',['decision_id','work_id','criterion_id','actor','verdict','reason'],{'decision_id':identifier,'work_id':identifier,'criterion_id':identifier,'actor':text,'verdict':{'enum':['accept','reject']},'reason':text}),
'action':obj('ActionRegister',['action_id','work_id','idempotency_key','description','risk'],{'action_id':identifier,'work_id':identifier,'idempotency_key':text,'description':text,'risk':{'enum':['low','standard','high','critical']}}),
'checkpoint':obj('Checkpoint',['checkpoint_id','work_id','summary','next_steps'],{'checkpoint_id':identifier,'work_id':identifier,'summary':text,'next_steps':{'type':'array','minItems':1,'items':text}}),
'candidate':obj('SkillCandidate',['candidate_id','purpose','path'],{'candidate_id':identifier,'purpose':text,'path':text}),
'task':obj('TaskEnvelopeV4',['task_id','title','objective','done_when','signals'],{'task_id':identifier,'title':text,'objective':text,'done_when':{'type':'array','minItems':1,'items':text},'signals':{'type':'object'}}),
'route':obj('AdaptiveRouteSignalsV4',[],{'pattern':{'enum':['answer','patch','build','debug','explore','research','experiment','audit','migrate','incident','monitor','recover','creative','data']},'domain':{'enum':['general','engineering','research','science','media','writing','business','data','operations']},'risk':{'enum':['low','standard','high','critical','unknown']},'router_mode':{'enum':['auto','suggest_only','pinned','manual','dry_run']},'requested_tier':{'enum':['direct','lite','standard','deep','program']},'steps':{'type':'integer','minimum':1},'dependencies':{'type':'integer','minimum':0},'external_systems':{'type':'integer','minimum':0},'independent_subtasks':{'type':'integer','minimum':0},'uncertainty':{'type':'integer','minimum':0,'maximum':3},'verification_demand':{'type':'integer','minimum':0,'maximum':2},'spans_sessions':{'type':'boolean'},'external_side_effect':{'type':'boolean'},'scope_authorized':{'type':'boolean'},'persistent_write_authorized':{'type':'boolean'}}),
'task-checkpoint':obj('TaskCheckpointV2',['checkpoint_id','task_id','summary','next_steps'],{'checkpoint_id':identifier,'task_id':identifier,'summary':text,'next_steps':{'type':'array','minItems':1,'items':text},'uncertain_actions':{'type':'array','items':text}})
}
docs['route']['additionalProperties'] = False
for name, data in docs.items():
    (ROOT/f'{name}.schema.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(len(docs),'input schemas generated')
