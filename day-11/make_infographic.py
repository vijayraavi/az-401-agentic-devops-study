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
ax.text(6,14.6,"AZ-401  |  Day 11: IaC, Config Management & Maintaining Pipelines",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Bicep · linter · what-if · deployment stacks · AVM · App Configuration · health · flaky tests · caching · retention · Fri 4 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=9.0,color="#dfe6e9")
tiles=[("LINT","bicepconfig.json\nerror = CI fails","#636e72"),("BUILD ONCE","main.json +\nparams artifact","#e1a100"),("WHAT-IF","stack-whatif:\n+ ~ - ↷ drift","#0984E3"),
       ("APPROVE","ADO env check\nGH reviewer","#e84393"),("STACK","az stack group\ncreate --yes","#00B894"),("CONFIG","App Config\nimport (labels)","#6C5CE7")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"Same artifact from what-if to apply  ·  AzureCLI@2 / BicepDeploy@0  ·  azure/login@v3 OIDC / azure/bicep-deploy@v2",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Deployment stacks (CLI 2.61.0+)",
"BOTH required on create:\n --action-on-unmanage\n    detachAll | deleteResources | deleteAll\n --deny-settings-mode\n    none | denyDelete | denyWriteAndDelete\nDeny = control plane only · ≤5 principals\nRoles: Deployment Stack Contributor / Owner\nComplete mode deprecating → use stacks",fs=10.6)
box(6.2,7.0,5.5,4.1,"#24292f","Bicep & config management",
"AVM: br/public:avm/res/... pinned version\n.bicepparam: CLI 2.53+ / Bicep 0.22+\nwhat-if can't evaluate reference(), listKeys(),\n   newGuid()/utcNow(), secure params\nApp Config: import = Data Owner,\n   export = Data Reader · Free = 1 per sub\nOS config: Azure Machine Configuration\n   (State Configuration retires 30 Sep 2027)",fs=10.6)
box(0.3,2.75,11.4,3.95,"#4834d4","Health · Optimise · Retention",
"Health: ADO Analytics tab (pass rate, top failing tasks, duration; 14 days) + OData PipelineRuns\n"
"            GitHub: Insights → Actions Performance Metrics (run/queue time, failure rate)\n"
"Flaky: ADO Project settings → Pipelines → Test management (fail → pass on rerun; exclude from summary)\n"
"            GitHub: no flaky flag · rerun failed jobs up to 30 days (gh run rerun --failed)\n"
"Optimise: Cache@2 / actions/cache (7 days unused; GH 10 GB) · shallow fetch · timeouts · concurrency · agent\n"
"ADO retention: project-level ONLY · artifacts ≤ runs · leases (REST) keep chosen runs · packages = feed\n"
"GH retention: 90 default · public 1–90 · private 1–400 · retention-days per artifact · since 1 Oct 2026\n"
"            also covers workflow runs, checks and commit statuses",fs=10.0)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (≈ ₹0 · you run everything · cleanup: stack delete, then group delete)",ha="center",fontsize=12.5,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: ADO · WIF SC + Stack Owner · lint (cache) → stack what-if → approval → stack (deleteResources + denyDelete)\n"
"     → App Config import · deny blocks delete · drift · remove = Delete · retention REST + lease · OData pass rate/duration\n"
"B: GitHub · UAMI + OIDC · lint → what-if (job summary) → reviewer → stack (detachAll) · remove = Detach · retention/cache API\n"
"C (optional): BicepDeploy@0 · azure/bicep-deploy@v2 · Bicep MCP server prompts",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
