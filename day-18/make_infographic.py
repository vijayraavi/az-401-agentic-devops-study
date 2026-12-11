import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False  # show $ literally
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(12, 15.5), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15.5); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.4):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.6)
ax.text(6,15.1,"AZ-401  |  Day 18: Mock Day: 2 timed case-study mocks + error log",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.6,"Fri 11 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST · 100 min (no labs) · ~40–60 Qs · pass 700/1000 · no penalty for guessing",ha="center",fontsize=9.2,color="#dfe6e9")
# timeline
tiles=[("MOCK 1","50 min\n25 Qs","#d63031"),("MARK","25 min\nlog misses","#e1a100"),("MOCK 2","50 min\n25 Qs","#d63031"),
       ("MARK","25 min\ntop-3 drills","#e1a100"),("RE-DRILL","Labs A·B·C\n₹0","#6C5CE7"),("CHEAT","1 page\n5 Qs","#00b894")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.45),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.53,t,ha="center",va="center",fontsize=10,weight="bold",color="white")
    ax.text(x+0.825,12.9,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x+1.72,13.17),(x+1.93,13.17),arrowstyle="-|>",mutation_scale=14,color="#FDCB6E",lw=2))
ax.text(6,11.95,"~2 min per question · mark & move after 3 min · review a case study BEFORE leaving it · after a break you can't go back",ha="center",fontsize=9.6,color="#FDCB6E",style="italic")
# domain weights bars
ax.add_patch(FancyBboxPatch((0.3,7.55),5.5,4.05,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#1e2448",ec="white",lw=1.5))
ax.text(3.05,11.28,"Domain weights (study guide)",ha="center",va="top",fontsize=13,weight="bold",color="white")
doms=[("Build & release pipelines",35,40,"#d63031","10"),("Processes & comms",15,20,"#0984e3","4"),("Security & compliance",15,20,"#6c5ce7","4"),
      ("Instrumentation",15,20,"#00b894","4"),("Source control",10,15,"#fdcb6e","3")]
for i,(n,lo,hi,c,q) in enumerate(doms):
    y=10.35-i*0.6
    ax.text(0.5,y+0.16,n,fontsize=9.3,color="white",va="center")
    ax.add_patch(FancyBboxPatch((2.75,y),1.9*lo/40,0.32,boxstyle="round,pad=0.01,rounding_size=0.08",fc=c,ec="none"))
    ax.add_patch(FancyBboxPatch((2.75+1.9*lo/40,y),1.9*(hi-lo)/40,0.32,boxstyle="round,pad=0.01,rounding_size=0.08",fc=c,ec="none",alpha=0.45))
    ax.text(2.75+1.9*hi/40+0.08,y+0.16,f"{lo}–{hi}% · {q}Q",fontsize=8.6,color="white",va="center")
ax.text(3.05,7.8,"Qs = per 25-question mock",ha="center",fontsize=8.4,color="#b2bec3",style="italic")
box(6.2,7.55,5.5,4.05,"#24292f","Case-study technique",
"1  Read the QUESTION first, then the tab\n2  Underline constraints: cost · no secrets ·\n    least privilege · plan · private network\n3  Map to a study-guide bullet\n4  Kill legacy: classic release, client\n    secrets, global PATs, vstoken issuer\n5  > 3 min → best guess + Mark for review\n6  Never leave a blank (no penalty)",fs=10.6)
box(0.3,3.3,5.5,3.95,"#0078d4","Top traps: ADO / Boards",
"AB# links: commit · PR DESCRIPTION · issue\n  NOT PR title or comments\nFixes AB# → state only on merge to default\nPolicies apply to the TARGET branch\n  required policy → PR-only (TF402455)\nWIF: connection first → COPY issuer+subject\n  → FIC → role · vstoken retires 1 Jul 2027\nCustom condition REPLACES succeeded()",fs=10.6)
box(6.2,3.3,5.5,3.95,"#e17055","Top traps: GitHub / Ops",
"Rulesets aggregate → STRICTEST wins\nOIDC sub …:environment:<env> if env used\n  else …:ref:refs/heads/<branch>\n  new repos: repo:OWNER@ID/REPO@ID\n  mismatch = AADSTS700213\nSRE Agent plans default Autonomous → Review\nSampled data: sum(ItemCount), percentilew\nFlaky = same commit failed AND passed",fs=10.6)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.6,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.68,"Error-log triage  ·  verify-the-miss labs (₹0; you run them and the cleanup)",ha="center",fontsize=10.2,weight="bold",color="#FDCB6E")
ax.text(6,1.5,"Root cause: K = didn't know · R = misread constraint · P = ADO↔GitHub mix-up · T = time → source link + cheat-sheet line + re-drill\n"
"Lab 0: rg-az401-day18 + id-az401-d18 (Reader) · Lab A: ADO WIF service connection (issuer/subject check) + policy on TARGET branch\n"
"Lab B: GitHub OIDC env vs ref subject (AADSTS700213 on purpose) + 2 rulesets → 2 approvals + AB# title vs body\n"
"Lab C: KQL flaky tests (make_set) · daily failure % (bin, countif) · dependency failures (sum ItemCount) · Score ≥ 80% = ready",ha="center",va="center",fontsize=8.9,color="white",linespacing=1.7)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
