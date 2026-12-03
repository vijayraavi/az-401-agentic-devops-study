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
ax.text(6,14.6,"AZ-401  |  Day 10: Deployment Strategies, Slots & Rollbacks",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"blue-green · canary · rings · flags · A/B · rolling · slots · revisions · hotfix · OIDC · Thu 3 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=9.4,color="#dfe6e9")
tiles=[("BLUE-GREEN","switch ALL\nswap = rollback","#0984E3"),("CANARY","small % first\nslot % · ACA weight","#e1a100"),("RINGS","internal → broad\nstage per ring","#6C5CE7"),
       ("FLAGS","deploy ≠ release\nkill switch","#e84393"),("A/B","variants +\nmetrics","#00B894"),("ROLLING","VM batches\nmaxParallel","#e17055")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"preDeploy → deploy → routeTraffic → postRouteTraffic → on: failure (rollback) | on: success (promote)",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","App Service slots (Azure DevOps lab)",
"Standard 5 · Premium/Isolated 20 · Free/Basic 0\nSwap: target slot settings → warm-up → route\nSticky = slot setting (stays with slot)\nPreview: --action preview → swap | reset\nAuto swap: NOT on Linux\nWarm-up statuses wrong → swap STOPPED\nTraffic % + x-ms-routing-name = canary\nRollback = swap again",fs=11.0)
box(6.2,7.0,5.5,4.1,"#24292f","Container Apps (GitHub lab)",
"Single (default) · Multiple · Labels (preview)\nWeights must total 100%\nPin stable BY NAME before a canary\n   (default rule = latest revision)\n--revision-suffix sha → app--sha\nLabel URL: app---label.domain\nazure/login@v3 OIDC · id-token: write\nsub …:environment:<env> (immutable IDs)",fs=11.0)
box(0.3,2.75,11.4,3.95,"#4834d4","Order · Hotfix · Resiliency · Artifacts",
"Order: dependsOn [Build, DB] / needs · DB change additive BEFORE app (swap-back must still work)\n\n"
"One at a time: Exclusive lock + lockBehavior sequential | runLatest  ·  GitHub concurrency (cancel-in-progress: false)\n\n"
"Hotfix: hotfix/* → SAME pipeline + gates, shorter canary · out-of-order stages need Manage stage run order\n\n"
"Resiliency: Health check (10 pings → out of LB, 1 h → replaced) · Query Azure Monitor alerts · on: failure\n\n"
"Tasks: AzureWebApp@1 · AzureAppServiceManage@0 · AzureContainerApps@1 · AzureCLI@2 · SqlAzureDacpacDeployment@1",fs=9.5)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (≈ ₹25–35 · delete rg-az401-day10 the same day)",ha="center",fontsize=13,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: ADO S1 Linux (≈ ₹8.18/h) · staging slot · WIF service connection · deployment job: deploy → 20% → probe\n"
"     → swap on success / clear routing on failure · warm-up gate · swap with preview · hotfix run\n"
"B: GitHub → GHCR → Container Apps (₹0 free grant) · UAMI + OIDC · 20% canary → reviewer → 100% · auto rollback\n"
"C (optional): App Configuration Free tier kill switch · Copilot prompts for deployment YAML",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
