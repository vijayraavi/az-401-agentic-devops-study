import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False  # show $ literally
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(12, 15.5), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15.5); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.0):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.6)
ax.text(6,15.1,"AZ-401  |  Day 17: Revision: Pipelines re-drill + KQL top-up",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.6,"Pipelines 35–40% · environments & checks · templates · OIDC/WIF · deployments · IaC · KQL · weak areas · Thu 10 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=8.4,color="#dfe6e9")
tiles=[("BUILD ONCE","lint + build\nBicep → artifact","#0984e3"),("DEV","template stage\nwhat-if + deploy","#00b894"),("SMOKE","output variable\nDeploy.step.var","#6C5CE7"),
       ("GATE","Approval /\nrequired reviewer","#e1a100"),("PROD","same artifact\nsame template","#d63031"),("OBSERVE","KQL: failure %\np95 · anomalies","#636e72")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.45),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.53,t,ha="center",va="center",fontsize=9.6,weight="bold",color="white")
    ax.text(x+0.825,12.9,s,ha="center",va="center",fontsize=8.3,color="white",linespacing=1.3)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x+1.72,13.17),(x+1.93,13.17),arrowstyle="-|>",mutation_scale=14,color="#FDCB6E",lw=2))
ax.text(6,11.95,"Checks live on the RESOURCE, not in YAML · a waiting approval holds no parallel job · missing environment = auto-created UNPROTECTED",ha="center",fontsize=9.6,color="#FDCB6E",style="italic")
box(0.3,7.55,5.5,4.05,"#0078d4","Azure Pipelines (YAML)",
"stages sequential · jobs parallel · dependsOn: []\ncustom condition REPLACES succeeded()\n${{ }} compile (removes) · $[ ] runtime\ntemplate: include · extends: + Required template\ndeployment job: no checkout, artifacts in deploy\nrunOnce output: Deploy.step.var (job twice)\npr: GitHub/Bitbucket only → Azure Repos policy\nWIF service connection · Entra token for REST",fs=10.9)
box(6.2,7.55,5.5,4.05,"#24292f","GitHub Actions",
"jobs parallel · needs · implicit success()\nreusable workflow: NO environment on caller\n  permissions only shrink → id-token: write\n  outputs: step → job → workflow_call → needs\nenvironment: ≤ 6 reviewers, wait ≤ 43,200 min\n  reviewers on Free/Pro need a PUBLIC repo\nOIDC sub …:environment:prod (immutable IDs)\nschedule / dispatch / workflow_run: default branch",fs=10.9)
box(0.3,3.3,5.5,3.95,"#00b894","Agents · deploys · IaC",
"VNet + no patching → Managed DevOps Pools\n  GitHub → larger runners + private networking\nhosted: 2 vCPU/7 GB · parallel jobs org-wide\nblue-green = swap (rollback = swap again)\ncanary %, rings, flags (kill switch), rolling VMs\nwhat-if → approval → same artifact\nstacks (not Complete) clean up removed resources\nretention: ADO project-level + leases",fs=10.9)
box(6.2,3.3,5.5,3.95,"#e17055","KQL top-up",
"summarize sum(ItemCount), sumif(…)\n  percentilew(DurationMs, ItemCount, 95)\nby bin(TimeGenerated, 1h) | render timechart\nmake-series … default=0 step 15m\n  | series_decompose_anomalies(x, 1.5)\njoin kind=inner (AppExceptions) on OperationId\nsort … | extend next(Result) → flaky / recovery\nAppRequests · DurationMs · Success · OperationId",fs=10.9)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.6,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.68,"Today's labs (₹0; you run everything and the cleanup)  +  weak-area one-liners",ha="center",fontsize=10.0,weight="bold",color="#FDCB6E")
ax.text(6,1.55,"0: rg-az401-day17 + deployer identity (Contributor on RG) · A: ADO WIF + stage template ×2 + prod Approval + Preview API\n"
"B: GitHub reusable deploy ×2 + day17-prod reviewer + OIDC environment subjects · C: 7 KQL drills on the demo workspace\n"
"D: gh aw 'pipeline doctor' (.md → .lock.yml, strict) · AB# only in commit/PR description · policies apply to target branch\n"
"KV-linked variable group = secrets only · secrets reach scripts via env: · AADSTS700213 = subject mismatch · GEI ≠ pipelines",ha="center",va="center",fontsize=9.0,color="white",linespacing=1.7)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
