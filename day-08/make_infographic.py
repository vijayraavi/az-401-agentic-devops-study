import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False  # show $ literally
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(12, 15), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.4):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.45)
ax.text(6,14.6,"AZ-401  |  Day 8: Pipelines Platform, Agents & Triggers",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Azure Pipelines vs GitHub Actions · agents/runners · licences · GitHub App · triggers · Tue 1 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=9.6,color="#dfe6e9")
tiles=[("MS-HOSTED","2 vCPU · fresh VM\nno VPN","#0984E3"),("SELF-HOSTED","agent 4.x · PAT /\ndevice code / SP","#636e72"),("MANAGED\nDEVOPS POOLS","VNet · custom img\nstateful ≤ 7 d","#00B894"),
       ("GH STANDARD","public: 4 vCPU free\nprivate: $ compute","#2d3436"),("GH LARGER","static IP · GPU\nAzure priv. net","#6C5CE7"),("GH SELF-HOST","free · ephemeral\nnot public repos","#e17055")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"Need VNet / bigger box / custom image?  ADO → Managed DevOps Pools   ·   GitHub → larger runners",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Azure Pipelines: cost & GitHub",
"Parallel job = 1 concurrent job, org-wide\nFree hosted: 1 job · 60 min/run · 1,800 min/mo\n   (enable by linking billing)\nExtra: $40 hosted · $15 self-hosted\nMDP = Azure VM cost + self-hosted jobs\nGitHub App → Checks, Azure Pipelines identity\nOAuth / PAT → your identity, no Checks\nPath-skipped PR build → NEUTRAL status",fs=12)
box(6.2,7.0,5.5,4.1,"#24292f","GitHub Actions: cost & agents",
"Standard runners FREE in public repos\nPrivate: included USD compute\n   Free $12 · Pro $18 · Linux $0.006/min\nLarger runners billed even when public\nCopilot cloud agent + code review use\n   Actions minutes (AI usage = AI Credits)\ncopilot-setup-steps.yml → runner choice\nPath-skipped workflow → check PENDING",fs=12)
box(0.3,2.75,11.4,3.95,"#4834d4","Trigger rules side by side   (Azure Pipelines  |  GitHub Actions)",
"CI:  trigger: branches/paths/tags · batch: true · [skip ci]  |  on.push: branches/paths('!x')/tags · concurrency\n\n"
"PR:   pr: (GitHub & Bitbucket Cloud) · merge commit · drafts/autoCancel  |  on.pull_request · merge ref · no run on conflict\n\n"
"Cron: schedules: UTC only · always · batch · per-branch · UI overrides YAML  |  schedule: timezone · default branch · ≥ 5 min\n\n"
"Chain: resources.pipelines trigger (default-branch filters!)  |  workflow_run (≤ 3 levels, default branch)\n\n"
"Manual: parameters + Run  |  workflow_dispatch inputs (≤ 25)\nBuild.Reason (ADO): IndividualCI · BatchedCI · PullRequest · Schedule\n"
"Paths: ADO case-sensitive, no variables · GH: paths XOR paths-ignore, no path filter on tag pushes",fs=9.5)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (₹0 for A–D · optional MDP ≈ ₹5–15, delete same day)",ha="center",fontsize=13,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: GitHub App + az401-day8-ci · branch/path filters · batch · draft PR · Check · ruleset\n"
"B: UTC schedules (always) · pipeline-completion trigger · default-branch trap\n"
"C: Copilot-drafted Actions: paths ! · tags · concurrency · timezone cron · dispatch · workflow_run\n"
"D: self-hosted agent (device code) + ephemeral runner   E: Managed DevOps Pool   F: MCP",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
