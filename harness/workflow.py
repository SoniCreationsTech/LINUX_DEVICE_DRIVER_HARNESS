"""Operator-driven, durable task workflow. No automatic model dispatch or publication."""
import hashlib
import json
import sqlite3
from pathlib import Path
from harness.policy import canonical

STAGES=('requirements','source','design','implementation','build','static_analysis','tests','review','evidence','approval')
ROUTES={'gpio':'gpio-pinctrl-expert','i2c':'i2c-expert','spi':'spi-expert','dma':'dma-memory-expert','irq':'concurrency-expert','character':'driver-developer','pcie':'pcie-expert','uart':'uart-expert','usb':'usb-expert','platform':'kernel-architect'}


class Workflow:
    def __init__(self,path:Path):
        self.path=path
        with sqlite3.connect(path) as c:
            c.execute('CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, input TEXT NOT NULL, step INTEGER NOT NULL, attempts INTEGER NOT NULL, status TEXT NOT NULL)')
            c.execute('CREATE TABLE IF NOT EXISTS events(task TEXT, step INTEGER, attempt INTEGER, status TEXT, evidence TEXT, PRIMARY KEY(task,step,attempt))')

    def start(self,task:str,inputs:dict):
        if not isinstance(task,str) or not task or set(inputs)!={'subsystem','candidate','target','requirements'} or not all(isinstance(v,str) and v.strip() for v in inputs.values()) or inputs['subsystem'] not in ROUTES:
            raise ValueError('invalid task contract')
        value=hashlib.sha256(canonical(inputs)).hexdigest()
        with sqlite3.connect(self.path) as c:
            c.execute('INSERT OR IGNORE INTO tasks VALUES (?,?,0,0,\'ACTIVE\')',(task,value))
            row=c.execute('SELECT input FROM tasks WHERE id=?',(task,)).fetchone()
            if row[0]!=value: raise ValueError('input changed; start a new task')
        return ROUTES[inputs['subsystem']]

    def advance(self,task,stage,status,evidence):
        if status not in {'PASS','FAIL','BLOCKED'} or not isinstance(evidence,str) or not evidence.strip(): raise ValueError('invalid result')
        if stage in {'review','evidence','approval'} and status=='PASS': raise PermissionError('trusted independent verification adapter required')
        with sqlite3.connect(self.path) as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT step,attempts,status FROM tasks WHERE id=?',(task,)).fetchone()
            if not row or row[2]!='ACTIVE' or row[0]>=len(STAGES) or STAGES[row[0]]!=stage: raise ValueError('invalid transition')
            step,attempt,_=row; attempt+=1
            c.execute('INSERT INTO events VALUES(?,?,?,?,?)',(task,step,attempt,status,evidence))
            if status=='PASS': c.execute('UPDATE tasks SET step=?,attempts=0 WHERE id=?',(step+1,task))
            elif attempt>=3 or status=='BLOCKED': c.execute("UPDATE tasks SET attempts=?,status='BLOCKED' WHERE id=?",(attempt,task))
            else: c.execute('UPDATE tasks SET attempts=? WHERE id=?',(attempt,task))

    def cancel(self,task):
        with sqlite3.connect(self.path) as c:
            c.execute("UPDATE tasks SET status='CANCELLED' WHERE id=? AND status='ACTIVE'",(task,))

    def state(self,task):
        with sqlite3.connect(self.path) as c:
            row=c.execute('SELECT step,attempts,status FROM tasks WHERE id=?',(task,)).fetchone()
            if not row: raise KeyError(task)
            return {'stage':STAGES[row[0]] if row[0]<len(STAGES) else None,'attempts':row[1],'status':row[2]}
