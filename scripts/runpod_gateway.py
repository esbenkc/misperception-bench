"""Use RunPod's interactive SSH gateway for a prepared Pod when direct TCP is unavailable."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import re
import select
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = '/workspace/misperception'


class Gateway:
    def __init__(self, host):
        if not re.fullmatch(r'[a-z0-9]+-[a-z0-9]+@ssh\.runpod\.io',host):
            raise ValueError('Expected the SSH gateway host from the Connect tab')
        self.proc = subprocess.Popen(['ssh','-tt','-o','BatchMode=yes','-o','ConnectTimeout=15',
                                      '-i',os.path.expanduser('~/.ssh/id_ed25519'),host],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        greeting = self.read(b'root@',30)
        if host.split('-')[0].encode() not in greeting:
            raise RuntimeError('Pod ID mismatch')
        self.execute('cd '+BASE)

    def read(self, marker, timeout):
        end=time.monotonic()+timeout
        result=bytearray()
        offset=0
        while result.find(marker,offset)<0:
            if time.monotonic()>end:
                raise TimeoutError('Gateway timed out')
            if select.select([self.proc.stdout],[],[],1)[0]:
                chunk=os.read(self.proc.stdout.fileno(),65536)
                if not chunk:
                    raise RuntimeError('SSH closed before completing the request')
                offset=max(0,len(result)-len(marker)+1)
                result.extend(chunk)
        return bytes(result)

    def execute(self,cmd):
        # Split markers so the echoed input line cannot impersonate output.
        line="printf 'MISP%s\\n' BEGIN; "+cmd+"; rc=$?; printf '\\nMISP%s%d%s\\n' EXIT \"$rc\" DONE; printf 'MISP%s\\n' FINISHED"
        self.proc.stdin.write((line+'\n').encode())
        self.proc.stdin.flush()
        result=self.read(b'MISPFINISHED',600)
        result=result.replace(b'\r',b'').split(b'MISPBEGIN\n',1)[1]
        payload,status=result.rsplit(b'\nMISPEXIT',1)
        if not status.startswith(b'0DONE'):
            raise RuntimeError(payload[:500].decode(errors='replace'))
        return payload

    def copy(self,remote,dest,expected=None):
        encoded=self.execute('base64 '+remote)
        data=base64.b64decode(b''.join(encoded.split()),validate=True)
        if expected and hashlib.sha256(data).hexdigest()!=expected:
            raise RuntimeError('Digest mismatch for '+remote)
        dest.write_bytes(data)

    def sync(self,plan):
        remote='runs/'+plan+'/'
        if plan=='v2.1-gguf':
            expected={'results.jsonl.gz','quality.csv','settings.json','metrics.md','metrics_categorical.md'}
            manifest=self.execute('cat '+remote+'REPORTS.sha256').decode()
            files={}
            for line in manifest.splitlines():
                digest,name=line.split()
                if name not in expected or name in files or not re.fullmatch('[a-f0-9]{64}',digest):
                    raise ValueError('Unexpected report or digest')
                files[name]=digest
            if set(files)!=expected:
                raise ValueError('Incomplete report manifest')
            folder=Path(tempfile.mkdtemp(prefix='runpod-'+plan+'.',dir=ROOT/'results'))
            for name,digest in files.items():
                self.copy(remote+name,folder/name,digest)
            (folder/'REPORTS.sha256').write_text(manifest)
            print('Verified',len(files),'files in',folder)
            return
        manifest=self.execute('cat '+remote+'SHA256SUMS').decode()
        files={}
        for line in manifest.splitlines():
            digest,name=line.split()
            if not re.fullmatch('[a-f0-9]{64}',digest) or not re.fullmatch(
                r'pod-(qwen3\.5-9b|sea-lion-v5-9b)-v2(?:\.1)?-(numeric|categorical)\.jsonl',name):
                raise ValueError('Unexpected result name or digest')
            files[name]=digest
        if len(files)!=(2 if plan=='pilot' else 4):
            raise ValueError('Incomplete manifest')
        folder=Path(tempfile.mkdtemp(prefix='runpod-'+plan+'.',dir=ROOT/'results'))
        for name,digest in files.items():
            self.copy(remote+name,folder/name,digest)
        self.copy(remote+'job.log',folder/'job.log')
        self.copy('environment.txt',folder/'environment.txt')
        (folder/'SHA256SUMS').write_text(manifest)
        print('Verified',len(files),'results in',folder)

    def close(self):
        self.proc.stdin.write(b'exit\n')
        self.proc.stdin.flush()
        self.proc.wait(timeout=15)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('host')
    ap.add_argument('action',choices=['check','status','start','sync'])
    ap.add_argument('plan',choices=['pilot','v2','v2.1','v2.1-gguf'],nargs='?',default='pilot')
    args=ap.parse_args()
    if args.plan=='v2.1-gguf' and args.action not in ('status','sync'):
        ap.error('Use status or sync for the detached GGUF queue')
    gateway=Gateway(args.host)
    try:
        if args.action=='sync':
            gateway.sync(args.plan)
        else:
            command={'check':'mountpoint /workspace && nvidia-smi -L && grep --color=never "^vllm==" environment.txt',
                     'status':('for f in launch.log handover.log runs/v2.1-gguf/{job,parallel,validation}.log '
                               'runs/v2.1-openrouter/job.log; do if test -f "$f"; then echo "$f"; tail -n 5 "$f"; fi; done'
                               if args.plan=='v2.1-gguf'
                               else f'tail -20 runs/{args.plan}/job.log'),
                     'start':f'.venv/bin/python study/scripts/runpod_job.py {args.plan} --start'}[args.action]
            print(gateway.execute(command).decode())
    finally:
        gateway.close()
