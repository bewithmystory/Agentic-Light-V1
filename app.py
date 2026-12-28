"""Agentic Light V1 native setup panel, with bundled runtime and explicit review."""
import json,sys,pathlib,subprocess,threading,os
import tkinter as tk
from tkinter import ttk,messagebox,scrolledtext
import native_core as core
P=pathlib.Path
APP_NAME='Agentic Light'
def stable_mac(root):
    if sys.platform!='darwin' or not getattr(sys,'frozen',False):return True
    bundle=P(sys.executable).resolve().parents[2]
    destination=P.home()/'Applications'/'Agentic Light.app'
    if bundle==destination:return True
    msg='Install this app in your personal Applications folder?\n'+str(destination)+'\nNo administrator access. Hooks will only be configured after launching that permanent copy.'
    if not messagebox.askyesno(APP_NAME,msg,parent=root):return False
    try:
        destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():subprocess.run(['/usr/bin/ditto',str(bundle),str(destination)],check=True)
        else:messagebox.showinfo(APP_NAME,'Opening existing installed app; no overwrite. Remove its integrations before replacing it.',parent=root)
        subprocess.run(['/usr/bin/open',str(destination)],check=True)
    except Exception as exc:messagebox.showerror(APP_NAME,str(exc),parent=root)
    return False
class Panel:
    def __init__(self,root):
        self.root=root;root.title('Agentic Light V1 • Setup & Control');root.geometry('760x670');root.minsize(680,600)
        style=ttk.Style(root)
        style.configure('Heading.TLabel',font=('Arial',21,'bold'))
        style.configure('Sub.TLabel',font=('Arial',11))
        frame=ttk.Frame(root,padding=20);frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Agentic Light V1',style='Heading.TLabel').pack(anchor='w')
        ttk.Label(frame,text='Local AI indicator • Dedicated Arduino Nano • No firmware flashing',style='Sub.TLabel').pack(anchor='w',pady=(0,12))
        statebox=ttk.LabelFrame(frame,text='Indicator status',padding=10);statebox.pack(fill='x',pady=(0,10))
        self.canvas=tk.Canvas(statebox,width=145,height=45,highlightthickness=0);self.canvas.pack(side='left')
        self.lamps=[self.canvas.create_oval(i*45+10,7,i*45+42,39,fill='#505050',outline='') for i in range(3)]
        self.status_label=ttk.Label(statebox,text='Stopped');self.status_label.pack(side='left',padx=15)
        controls=ttk.Frame(statebox);controls.pack(side='right')
        self.buttons=[]
        for label,fn in [('Start',self.start),('Stop',lambda:self.work(core.stop)),('Test LEDs',lambda:self.work(core.test)),('Remove hooks',self.remove)]:
            b=ttk.Button(controls,text=label,command=fn);b.pack(side='left',padx=2);self.buttons.append(b)
        setup=ttk.LabelFrame(frame,text='1. Choose local integrations and device',padding=10);setup.pack(fill='x')
        row=ttk.Frame(setup);row.pack(fill='x')
        self.agents={name:tk.BooleanVar(value=True) for name in ('codex','claude','copilot')}
        for name,title in [('codex','Codex'),('claude','Claude Code'),('copilot','GitHub Copilot')]:ttk.Checkbutton(row,text=title,variable=self.agents[name]).pack(side='left',padx=(0,15))
        self.sim=tk.BooleanVar(value=False);ttk.Checkbutton(setup,text='Simulation only (no Nano USB connection)',variable=self.sim,command=self.invalidate).pack(anchor='w',pady=4)
        ttk.Label(setup,text='Disconnect every other board (including CNC Uno); close Serial Monitor.').pack(anchor='w')
        prow=ttk.Frame(setup);prow.pack(fill='x',pady=5)
        self.device=ttk.Combobox(prow,state='readonly',width=55);self.device.pack(side='left',fill='x',expand=True)
        ttk.Button(prow,text='Refresh ports',command=self.refresh).pack(side='right',padx=(6,0))
        self.confirm=tk.BooleanVar(value=False)
        ttk.Checkbutton(setup,text='I confirm only the dedicated, pre-flashed Nano is connected.',variable=self.confirm).pack(anchor='w')
        ttk.Label(frame,text='2. Review the exact settings changes (no permission changes)',style='Sub.TLabel').pack(anchor='w',pady=(12,4))
        self.preview=scrolledtext.ScrolledText(frame,height=10,wrap='word',font=('Courier',9));self.preview.pack(fill='both',expand=True)
        row=ttk.Frame(frame);row.pack(fill='x',pady=8)
        self.review=ttk.Button(row,text='Preview selected hooks',command=self.plan);self.review.pack(side='left')
        self.apply=ttk.Button(row,text='Approve, configure & start',command=self.configure,state='disabled');self.apply.pack(side='right')
        ttk.Label(frame,text='After setup, restart each agent and review its own hook trust UI. Do not grant blanket trust.',wraplength=700).pack(anchor='w')
        for v in self.agents.values():v.trace_add('write',lambda *a:self.invalidate())
        self.device.bind('<<ComboboxSelected>>',lambda e:self.invalidate())
        self.changes=None;self.ports=[];self.busy=False;self.refresh();self.poll()
    def invalidate(self):
        self.changes=None;self.apply.configure(state='disabled')
    def refresh(self):
        self.invalidate();self.confirm.set(False)
        try:self.ports=core.list_ports();self.device['values']=[p['device']+' — '+p['description'] for p in self.ports];self.device.set('')
        except Exception as exc:messagebox.showerror(APP_NAME,'Port listing failed: '+str(exc),parent=self.root)
    def plan(self):
        try:
            selected=[a for a,v in self.agents.items() if v.get()]
            if not selected:raise ValueError('Choose at least one integration')
            self.changes=core.plan(selected)
            self.preview.delete('1.0','end')
            self.preview.insert('end','Only the entries shown below will be appended or created. Backups retained.\n\n')
            for agent,path,old,new,existed,tpl in self.changes:self.preview.insert('end',agent+' → '+str(path)+'\n'+json.dumps(tpl,indent=2)+'\n\n')
            self.apply.configure(state='normal')
        except Exception as exc:self.invalidate();messagebox.showerror(APP_NAME,str(exc),parent=self.root)
    def configure(self):
        if not self.changes:return
        sim=self.sim.get();idx=self.device.current()
        if not sim and (idx<0 or not self.confirm.get()):messagebox.showwarning(APP_NAME,'Choose the dedicated Nano port and tick confirmation first.',parent=self.root);return
        selected=None if sim else self.ports[idx]
        if not messagebox.askyesno(APP_NAME,'Apply only the reviewed hook changes, '+('without hardware' if sim else 'using '+selected['device'])+', and launch the local service?\nNo firmware upload or security policy changes.',parent=self.root):return
        changes=self.changes;self.invalidate()
        def fn():
            core.apply(changes,selected,sim);return core.start()
        self.work(fn,success='Configured. Restart your agents and review their normal hook approvals.')
    def start(self):
        try:
            cfg=core.read(core.CONFIG)
            if not cfg:raise ValueError('Configure integrations first')
            if not cfg['dry_run'] and not messagebox.askyesno(APP_NAME,'Confirm only the dedicated Nano '+cfg['port']+' is connected and Serial Monitor is closed.',parent=self.root):return
            self.work(core.start)
        except Exception as exc:messagebox.showerror(APP_NAME,str(exc),parent=self.root)
    def remove(self):
        if messagebox.askyesno(APP_NAME,'Stop service and remove only this app’s own reviewed hooks? Other settings and backups are retained.',parent=self.root):self.work(core.remove,success='Integrations removed. Restart your agents. You may now uninstall the app.')
    def work(self,fn,success=None):
        if self.busy:return
        self.busy=True
        for b in self.buttons+[self.review,self.apply]:b.configure(state='disabled')
        def runner():
            try:result=fn();self.root.after(0,lambda:self.complete(result,None,success))
            except Exception as exc:self.root.after(0,lambda error=str(exc):self.complete(None,error,None))
        threading.Thread(target=runner,daemon=True).start()
    def complete(self,result,error,success):
        self.busy=False
        for b in self.buttons+[self.review]:b.configure(state='normal')
        if error:messagebox.showerror(APP_NAME,error,parent=self.root)
        elif success:messagebox.showinfo(APP_NAME,success,parent=self.root)
        elif isinstance(result,list):messagebox.showinfo(APP_NAME,'Test commands sent: '+str(result)+'\nPhysical LED observation is required.',parent=self.root)
    def poll(self):
        state=core.status();colors=['#505050']*3
        light=state['light']
        if light=='R':colors[0]='#d84439'
        elif light in ('Y','B'):colors[1]='#eab53a' if light=='Y' or int(__import__('time').monotonic()*2)%2==0 else '#505050'
        elif light=='G':colors[2]='#39a85c'
        for lamp,color in zip(self.lamps,colors):self.canvas.itemconfigure(lamp,fill=color)
        self.status_label.configure(text=state['state'].capitalize()+' • '+state['device'])
        self.root.after(600,self.poll)
def main():
    root=tk.Tk();root.withdraw()
    if getattr(sys,'frozen',False) and sys.platform=='win32':
        expected=P(os.environ['LOCALAPPDATA'])/'Programs'/'Agentic Light V1'
        if P(sys.executable).resolve().parent!=expected.resolve():
            messagebox.showerror(APP_NAME,'Use the per-user Setup EXE to install in the permanent location before configuring hooks.',parent=root)
            root.destroy();return
    if not stable_mac(root):root.destroy();return
    Panel(root);root.deiconify();root.mainloop()
if __name__=='__main__':main()
