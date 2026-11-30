"""Build the bundled module in a trusted local environment, never load it.

This is NOT an untrusted-code sandbox. Run only operator-reviewed inputs.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def hashfile(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()


def atomic_json(path,value):
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,delete=False,encoding='utf-8') as f:
        json.dump(value,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno());tmp=Path(f.name)
    os.replace(tmp,path)


def build(headers:Path,output:Path,timeout:int=180)->dict:
    if type(timeout) is not int or not 1<=timeout<=600:raise ValueError('invalid timeout')
    output.mkdir(parents=True,exist_ok=True)
    # Every invocation has independent evidence; no shared current PASS pointer.
    run=output/uuid.uuid4().hex;run.mkdir(mode=0o700)
    report={'run_id':run.name,'status':'BLOCKED','exit_code':None,'runtime':'NOT_RUN','hardware':'NOT_RUN','architecture':platform.machine(),'headers':str(headers),'isolation':'trusted inputs only; no sandbox claimed'}
    atomic_json(run/'build.json',report);started=time.monotonic()
    try:
        headers=headers.resolve(strict=True)
        if not (headers/'Makefile').is_file():raise ValueError('invalid prepared headers')
        make=shutil.which('make',path='/usr/bin:/bin');gcc=shutil.which('gcc',path='/usr/bin:/bin')
        if not make or not gcc:raise ValueError('build tools unavailable')
        env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','HOME':str(run),'TMPDIR':str(run)}
        report.update(headers=str(headers),kernel_identity=headers.name,header_makefile_sha256=hashfile(headers/'Makefile'),config_sha256=hashfile(headers/'.config') if (headers/'.config').is_file() else None,toolchain=subprocess.check_output([gcc,'--version'],env=env,text=True,timeout=5).splitlines()[0])
        with tempfile.TemporaryDirectory(dir=run,prefix='module-') as tmp:
            module=Path(tmp);inputs={}
            for name in ('Makefile','kf_echo.c'):
                source=ROOT/'examples/char_device'/name;shutil.copyfile(source,module/name);inputs[name]=hashfile(module/name)
            argv=[make,'-C',str(headers),f'M={module}','W=1','-j2','modules'];report.update(command=argv,inputs=inputs)
            # Direct file output avoids unbounded memory; cap file size via child rlimit.
            import resource
            def limits():
                resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024*1024,16*1024*1024))
                resource.setrlimit(resource.RLIMIT_CORE,(0,0))
            with (run/'build.log').open('wb') as log:
                proc=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True,preexec_fn=limits)
                try:code=proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL);proc.wait();code=124
            report['exit_code']=code;artifact=module/'kf_echo.ko'
            if code==0 and artifact.is_file() and artifact.stat().st_size>0:
                shutil.copyfile(artifact,run/'kf_echo.ko.tmp');os.replace(run/'kf_echo.ko.tmp',run/'kf_echo.ko');report.update(status='PASS',artifact_sha256=hashfile(run/'kf_echo.ko'))
            else:report['status']='FAIL'
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        report.update(status='BLOCKED',error=type(exc).__name__)
        (run/'kf_echo.ko').unlink(missing_ok=True);(run/'kf_echo.ko.tmp').unlink(missing_ok=True)
    report['duration_seconds']=round(time.monotonic()-started,3)
    if (run/'build.log').is_file():report['log_sha256']=hashfile(run/'build.log')
    atomic_json(run/'build.json',report);return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--headers',required=True,type=Path);p.add_argument('--output',type=Path,default=ROOT/'artifacts/echo');a=p.parse_args();r=build(a.headers,a.output);print(json.dumps(r,indent=2));return 0 if r['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
