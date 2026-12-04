"""Portable UPAW installation and host capability reporting.

Profiles are location *hints* only, never claims of host implementation,
permissions, or verified runtime compatibility. Every mutation is explicit.
"""
from __future__ import annotations
import json
import hashlib
import os
import shutil
import sys
import tempfile
import uuid
import re
from datetime import datetime, timezone
from pathlib import Path
from .core import WorkflowError, require, canonical, file_digest, json_object, VERSION
from .distribution import (IGNORED, MAX_ARCHIVE_BYTES, MAX_MEMBER_BYTES,
                           _is_historical_single_skill_archive)

SKILL_NAME='universal-persistent-agent-workflow'
MARKETPLACE_METADATA='.agents/plugins/marketplace.json'
# Paths are candidate installation surfaces, not compatibility certification.
PATHS={
 'generic':None,
 'agents':'.agents/skills',
 'codex':'.agents/skills',
 'claude-code':'.claude/skills',
 'cursor':'.cursor/skills',
 'antigravity':'.agents/skills',
 'gemini-cli':'.gemini/skills',
 'hermes':'.hermes/skills',
 'deepseek-harness':'.dsh/skills',
 'opencode':'.opencode/skills',
 'orca':'.agents/skills',
 'github-copilot':'.github/skills',
 'cline':'.cline/skills',
 'roo-code':'.roo/skills',
 'qwen-code':'.qwen/skills',
 'kiro':'.kiro/skills',
 'factory':'.factory/skills',
 'pi':None,
 'aider':None,
 'other':None,
}


def _source_root():
    root=Path(__file__).resolve().parents[2]
    require((root/'SKILL.md').is_file() and (root/'scripts/upaw.py').is_file(),
            'Complete source package not present: use the extracted ZIP for installation')
    return root


def profiles():
    return {'ok':True,'profiles':[{'id':k,'relative_skill_parent':v,
               'discovery_verified':False,'native_install_assumption': 'manual' if v is None else 'profile-hint'}
              for k,v in PATHS.items()],
            'note':'Directory hints require host-specific discovery/activation verification; no permission is implied'}


def capability_report(workspace:Path, profile='generic'):
    require(profile in PATHS,'Unknown host profile')
    p=workspace.resolve()
    require(p.is_dir(),'Workspace must exist')
    import shutil as s
    return {'ok':True,'profile':profile,'workspace':str(p),'facts':{
        'python_3_11_plus':sys.version_info>=(3,11),'git_on_path':s.which('git') is not None,
        'workspace_exists':p.is_dir(),'upaw_database_present':(p/'.upaw'/'state.sqlite').is_file(),
        'skill_directory_hint':PATHS[profile],
    },'not_inferred':['host permissions','native skill discovery','shell authorization','remote runtime',
                       'network access','sandbox isolation','external receipt verification'],
      'status':'local-environment-facts-only','note':'Probe host behavior and authorization separately'}


def _assert_no_symlink_chain(path:Path):
    path=path.absolute()
    for d in (path,*path.parents):
        require(not d.is_symlink(),f'Symlink directory/path refused: {d}')


def destination(target:Path,profile:str):
    require(profile in PATHS,'Unknown profile; use profiles to inspect known options')
    require(target.exists() and target.is_dir(),'Target project must be an existing directory')
    root=target.resolve()
    _assert_no_symlink_chain(target)
    parent=PATHS[profile]
    dest=(root / parent / SKILL_NAME) if parent else (root/SKILL_NAME)
    require(dest.resolve().is_relative_to(root),'Skill destination must remain within target')
    _assert_no_symlink_chain(dest)
    return dest


def _copy_source(source:Path,stage:Path):
    manifest=json_object(source/'MANIFEST.json')
    include_marketplace=any(isinstance(entry,dict) and entry.get('path')==MARKETPLACE_METADATA
                            for entry in manifest.get('files',[]))
    omit=set(IGNORED)|{'.upaw-local','__pycache__','.pytest_cache','.mypy_cache','.ruff_cache',
                       '.hypothesis','venv','*.egg-info'}
    def ignore(path,names):
        current=Path(path).resolve()
        relative=current.relative_to(source.resolve()).as_posix()
        if include_marketplace and relative=='.':
            return [n for n in names if n!='.agents' and
                    (n in omit or n.endswith('.egg-info') or n.endswith('.pyc') or n.endswith('.pyo'))]
        if include_marketplace and relative=='.agents':
            return [n for n in names if n!='plugins']
        if include_marketplace and relative=='.agents/plugins':
            return [n for n in names if n!='marketplace.json']
        if relative=='docs/superpowers':
            return [n for n in names if n=='plans']
        if relative=='distributions':
            return [n for n in names if _is_historical_single_skill_archive(Path(relative)/n)
                    or n in omit or n.endswith('.egg-info') or n.endswith('.pyc') or n.endswith('.pyo')]
        return [n for n in names if n in omit or n.endswith('.egg-info') or n.endswith('.pyc') or n.endswith('.pyo')]
    shutil.copytree(source,stage,ignore=ignore,symlinks=False)



def verify_source_package(source:Path):
    """Check shipped manifest before copying; checksum is not a digital signature."""
    f=source/'MANIFEST.json'
    require(f.is_file() and not f.is_symlink(),'Source manifest missing or unsafe')
    m=json_object(f)
    require(m.get('version')==VERSION,'Source manifest version mismatch')
    require(m.get('package')==SKILL_NAME,'Unexpected source package identity')
    entries=m.get('files')
    require(isinstance(entries,list) and 1 <= len(entries) <= 10000,'Manifest must contain a bounded nonempty file list')
    expected=set()
    checked_members=[]
    total_bytes=0
    for entry in entries:
        require(isinstance(entry,dict) and set(entry)=={'path','sha256','bytes'},'Invalid manifest member record')
        rel=entry.get('path')
        require(isinstance(rel,str) and rel and not Path(rel).is_absolute() and '\\' not in rel and ':' not in rel
                and not any(part in ('','.','..') for part in rel.split('/')),'Unsafe manifest path')
        require(rel not in expected,'Repeated manifest path')
        require(isinstance(entry.get('sha256'),str) and re.fullmatch('[a-f0-9]{64}',entry['sha256']), 'Invalid manifest digest')
        require(type(entry.get('bytes')) is int and entry['bytes'] >= 0,'Invalid manifest byte count')
        require(entry['bytes'] <= MAX_MEMBER_BYTES,f'Source member too large: {rel}')
        expected.add(rel)
        candidate=source/rel
        _assert_no_symlink_chain(candidate)
        require(candidate.resolve().is_relative_to(source.resolve()),'Manifest path escapes source')
        require(candidate.is_file() and not candidate.is_symlink(),f'Missing/unsafe package member: {rel}')
        size=candidate.stat().st_size
        require(size <= MAX_MEMBER_BYTES,f'Source member too large: {rel}')
        total_bytes+=size
        require(total_bytes <= MAX_ARCHIVE_BYTES,'Source package total size exceeds the installation budget')
        checked_members.append((rel,candidate,entry,size))
    # Complete the bounded size preflight for every member before reading any
    # contents. This prevents a late oversized file from following unnecessary
    # hashing (and before install starts copying the source tree).
    for rel,candidate,entry,size in checked_members:
        h,verified_size=file_digest(candidate)
        require(verified_size==size,'Package member changed while hashing: ' + rel)
        require(h==entry.get('sha256') and size==entry.get('bytes'),f'Package member altered: {rel}')
    ignore=set(IGNORED)|{'.upaw-local','__pycache__','.pytest_cache','.mypy_cache','.ruff_cache',
                         '.hypothesis','venv'}
    def ignored_member(path:Path):
        relative=path.as_posix()
        if relative==MARKETPLACE_METADATA:
            return False
        if relative=='docs/superpowers/plans' or relative.startswith('docs/superpowers/plans/'):
            return True
        return (any(part in ignore or part.endswith('.egg-info') for part in path.parts)
                or _is_historical_single_skill_archive(path)
                or path.suffix in ('.pyc','.pyo'))
    for p in source.rglob('*'):
        if not ignored_member(p.relative_to(source)):
            require(not p.is_symlink(), 'Symlink in source distribution')
    current={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()
             and p.name not in ('MANIFEST.json','.upaw-install.json')
             and not ignored_member(p.relative_to(source))}
    require(current==expected, 'Unexpected/missing files in source package')
    require({'SKILL.md','scripts/upaw.py','src/upaw/core.py'} <= expected,'Incomplete source distribution')
    return len(expected)


def install(*,target:Path,profile:str='generic',apply=False,replace=False):
    dest=destination(target,profile)
    source=_source_root()
    require(not dest.is_relative_to(source) and not source.is_relative_to(dest),'Do not recursively install into source package')
    exists=dest.exists()
    if exists:
        require(dest.is_dir() and not dest.is_symlink(),'Existing destination not a safe directory')
        marker=dest/'.upaw-install.json'
        require(marker.is_file(),'Destination occupied by non-UPAW files; will not overwrite')
        try:
            m=json.loads(marker.read_text(encoding='utf-8'))
            require(m.get('package')==SKILL_NAME,'Unrecognized destination marker')
        except (json.JSONDecodeError, UnicodeError, OSError) as exc:raise WorkflowError(f'Invalid installation marker: {exc}')
        require(replace,'Existing UPAW installation: use --replace with --apply')
    result={'ok':True,'profile':profile,'source':str(source),'destination':str(dest),
            'exists':exists,'applied':False,'discovery_verified':False,
            'note':'Installation does not grant tools, authorization or guaranteed native discovery'}
    if not apply:return result
    result['verified_source_files']=verify_source_package(source)
    dest.parent.mkdir(parents=True,exist_ok=True)
    _assert_no_symlink_chain(dest.parent)
    stage=dest.parent/f'.{SKILL_NAME}.staging-{uuid.uuid4().hex}'
    backup=None
    try:
        _copy_source(source,stage)
        # Recheck the staged snapshot before replacing anything: source bytes
        # may have changed between initial verification and copying.
        verify_source_package(stage)
        (stage/'.upaw-install.json').write_text(canonical({'package':SKILL_NAME,'version':VERSION,'profile':profile})+'\n',encoding='utf-8')
        if exists:
            backup=dest.parent/f'.{SKILL_NAME}.backup-{uuid.uuid4().hex}'
            dest.rename(backup)
        try:stage.rename(dest)
        except Exception:
            if backup is not None and backup.exists() and not dest.exists():backup.rename(dest)
            raise
    finally:
        if stage.exists():shutil.rmtree(stage)
    result.update({'applied':True,'backup':str(backup) if backup else None})
    return result


def uninstall(*,target:Path,profile:str='generic',apply=False):
    dest=destination(target,profile)
    require(dest.is_dir() and (dest/'.upaw-install.json').is_file(),'No managed UPAW installation at destination')
    marker=json.loads((dest/'.upaw-install.json').read_text(encoding='utf-8'))
    require(marker.get('package')==SKILL_NAME,'Destination is not a managed UPAW installation')
    result={'ok':True,'destination':str(dest),'applied':False,'note':'Uninstall quarantines installed files; it never silently deletes user data'}
    if not apply:return result
    tomb=dest.parent/f'.{SKILL_NAME}.removed-{uuid.uuid4().hex}'
    dest.rename(tomb)
    result.update({'applied':True,'quarantine':str(tomb)})
    return result
