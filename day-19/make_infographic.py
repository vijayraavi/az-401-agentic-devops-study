import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False  # show $ literally
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(12, 15.5), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15.5); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.2):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.6)
ax.text(6,15.1,"AZ-401  |  Day 19: Final revision + exam-day plan",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.6,"Sat 12 Dec 2026 · EXAM Sun 13 Dec, 1:30 PM IST · test centre (Pearson VUE) · pass 700/1000 · no guessing penalty · beta: no score on the day",ha="center",fontsize=8.8,color="#dfe6e9")
# exam-day timeline
tiles=[("WAKE","7:00 AM\nlight meal","#00b894"),("SKIM","9–11 AM\ncheat sheet","#0984e3"),("BAG","ID + booking\nconfirmation","#fdcb6e"),
       ("ARRIVE","12:30 PM\n(30 min early)","#e17055"),("CHECK-IN","ID · signature\nphoto · locker","#6C5CE7"),("EXAM","1:30 PM IST\n100 min","#d63031")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    tc="#222" if c=="#fdcb6e" else "white"
    ax.add_patch(FancyBboxPatch((x,12.45),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.53,t,ha="center",va="center",fontsize=10,weight="bold",color=tc)
    ax.text(x+0.825,12.9,s,ha="center",va="center",fontsize=8.6,color=tc,linespacing=1.3)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x+1.72,13.17),(x+1.93,13.17),arrowstyle="-|>",mutation_scale=14,color="#FDCB6E",lw=2))
ax.text(6,11.95,"Confirmation email sets the arrival time · name on ID must match the booking exactly · phone, watch, wallet → locker",ha="center",fontsize=9.4,color="#FDCB6E",style="italic")
# domain weights
ax.add_patch(FancyBboxPatch((0.3,7.55),5.5,4.05,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#1e2448",ec="white",lw=1.5))
ax.text(3.05,11.28,"Domain weights (study guide)",ha="center",va="top",fontsize=13,weight="bold",color="white")
doms=[("Build & release pipelines",35,40,"#d63031","11"),("Processes & comms",15,20,"#0984e3","5"),("Security & compliance",15,20,"#6c5ce7","5"),
      ("Instrumentation",15,20,"#00b894","5"),("Source control",10,15,"#fdcb6e","4")]
for i,(n,lo,hi,c,q) in enumerate(doms):
    y=10.35-i*0.6
    ax.text(0.5,y+0.16,n,fontsize=9.3,color="white",va="center")
    ax.add_patch(FancyBboxPatch((2.75,y),1.9*lo/40,0.32,boxstyle="round,pad=0.01,rounding_size=0.08",fc=c,ec="none"))
    ax.add_patch(FancyBboxPatch((2.75+1.9*lo/40,y),1.9*(hi-lo)/40,0.32,boxstyle="round,pad=0.01,rounding_size=0.08",fc=c,ec="none",alpha=0.45))
    ax.text(2.75+1.9*hi/40+0.08,y+0.16,f"{lo}–{hi}% · {q}Q",fontsize=8.6,color="white",va="center")
ax.text(3.05,7.8,"Qs = share of the 30-question rapid fire",ha="center",fontsize=8.4,color="#b2bec3",style="italic")
box(6.2,7.55,5.5,4.05,"#24292f","Time & question tactics",
"~1.5–2 min per question (100 min seat)\nMark & move after 3 min\nCase study: read the QUESTIONS first\nBreak = clock keeps running AND you\n   can't go back to questions seen before\nMS Learn button works, but clock runs\nNever leave a blank (no penalty)",fs=10.4)
box(0.3,3.3,5.5,3.95,"#0078d4","Top traps: auth & gates",
"Secretless = WIF / OIDC, never a secret or PAT\nADO: connection -> COPY issuer+subject\n   -> federated credential -> role\nGitHub sub: ...:environment:ENV  else  ...:ref:BRANCH\n   mismatch = AADSTS700213 · needs id-token: write\nEnv approvals/checks gate EVERY pipeline;\n   ManualValidation@1 = one pipeline\nRulesets: strictest wins, tags too; ADO = TARGET branch",fs=9.6)
box(6.2,3.3,5.5,3.95,"#e17055","Top traps: data & agents",
"Sampled telemetry: sum(ItemCount), percentilew\nAB# in PR DESCRIPTION, not the title\nCloud-agent MCP: no OAuth · COPILOT_MCP_* secrets\nADO MCP read-only: X-MCP-Readonly: true\ngh aw: read-only agent, writes via safe-outputs\nOut-of-order stage run needs 'Manage stage run order'\nGlobal ADO PATs stop 27 Jan 2027",fs=9.6)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.6,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.68,"Tonight: 30 rapid-fire Qs (target 24+) · light smoke labs (₹0, read-only) · then SLEEP",ha="center",fontsize=10.6,weight="bold",color="#FDCB6E")
ax.text(6,1.5,"Bring: ONE original, unexpired government photo ID with signature (passport / plastic driving licence safest; Aadhaar = UIDAI PVC card)\n"
"New this week: pull_request_target blocked by default (public repos) · secret scanning for Actions logs GA · Copilot code review for Azure Repos GA\n"
"Azure DevOps connector for Copilot (preview) · Agentic Autofix for GHAzDO (preview) · study guide unchanged (updated 2026-10-13)\n"
"Reschedule/cancel needs 24 h notice · no score on the day: beta results come weeks later, after the exam goes live",ha="center",va="center",fontsize=8.7,color="white",linespacing=1.7)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
