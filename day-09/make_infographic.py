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
ax.text(6,14.6,"AZ-401  |  Day 9: Multi-stage YAML, Templates & Approvals",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"stages · matrix · templates · variables · environments · reusable workflows · gh aw · Wed 2 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=9.4,color="#dfe6e9")
tiles=[("STAGES","sequential default\ndependsOn: [] = ∥","#0984E3"),("CONDITIONS","custom REPLACES\nsucceeded()","#d63031"),("MATRIX","ADO maxParallel\nGH fail-fast · 256","#00B894"),
       ("TEMPLATES","template = reuse\nextends = enforce","#6C5CE7"),("VARIABLES","job>stage>root\ngroups: authorize","#e17055"),("ENVIRONMENTS","approvals · checks\nreviewers · timer","#2d3436")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"${{ }} compile time (can REMOVE stages)   ·   $[ ] runtime (variables + conditions)   ·   $( ) macro",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Azure Pipelines",
"Output var: isOutput=true + named step\n   stageDependencies.Stage.Job.outputs['step.v']\n   (producing stage must be in dependsOn)\nextends + stepList filter + Required template\nChecks: static → approvals → dynamic → lock\nVariable group secrets → only via env:\nDeployment job: no checkout · runOnce/canary\nApproval timeout → stage SKIPPED",fs=11.2)
box(6.2,7.0,5.5,4.1,"#24292f","GitHub Actions",
"Reusable workflow = JOBS (workflow_call)\n   environment: on the CALLED job only\n   ≤ 10 levels · 50 workflows per run\nComposite action = STEPS · shell: required\nneeds + if (implicit success())\nReviewers ≤ 6 · wait timer · branch rules\n   Free/Pro: PUBLIC repos only\nMissing environment → auto-created, no rules",fs=11.2)
box(0.3,2.75,11.4,3.95,"#4834d4","GitHub Agentic Workflows (GA 28 Oct 2026)   gh aw",
"workflow.md (frontmatter + instructions)  →  gh aw compile  →  workflow.lock.yml   (commit BOTH; never edit .lock)\n\n"
"Frontmatter: on · permissions (read-only) · engine: copilot · tools.github.toolsets · network · safe-outputs · timeout-minutes\n\n"
"Jobs: pre_activation → activation → agent (read-only) → detection (threat scan) → safe_outputs (writes) → conclusion\n\n"
"Personal repo: COPILOT_GITHUB_TOKEN = fine-grained PAT (Copilot Requests: Read) · copilot-requests: write = org repos only\n\n"
"Observe & cap: gh aw status · logs · audit · strict mode (default) · max comments · short timeout",fs=9.5)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (₹0 Azure · Copilot AI Credits only for Lab C)",ha="center",fontsize=13,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: ADO extends template · Build (matrix) → Deploy_dev → Deploy_prod · variable groups · Approval + Required template\n"
"     · preview finalYaml · deployProd=false removes prod · bypass pipeline blocked\n"
"B: GitHub composite action · matrix · reusable deploy workflow · day9-prod reviewer + wait timer + branch rule\n"
"C: first agentic workflow: PR pipeline-YAML reviewer (safe-output add-comment)   D: Copilot + MCP",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
