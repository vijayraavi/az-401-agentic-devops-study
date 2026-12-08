import matplotlib; matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False  # show $ literally
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(12, 15), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.4):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.6)
ax.text(6,14.6,"AZ-401  |  Day 15: Instrumentation for Azure DevOps & GitHub",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Flow & recovery dashboards · Log Analytics via Logs Ingestion API · Projects insights · failure alerts · Tue 8 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=8.6,color="#dfe6e9")
# pipeline of telemetry
tiles=[("RUN","ADO pipeline /\nGitHub workflow","#0078D4"),("SEND","always() step /\nworkflow_run","#24292f"),("INGEST","Logs Ingestion API\nDirect DCR","#e1a100"),
       ("STORE","Log Analytics\nDevOpsRuns_CL","#00B894"),("ALERT","log search alert\n+ action group","#d63031"),("SEE","dashboards\n+ Grafana","#6C5CE7")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white")
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.4,color="white",linespacing=1.3)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x+1.72,12.72),(x+1.93,12.72),arrowstyle="-|>",mutation_scale=14,color="#FDCB6E",lw=2))
ax.text(6,11.45,"Identity: WIF / OIDC → managed identity with Monitoring Metrics Publisher on the DCR · no secrets · DCE only for Private Link",ha="center",fontsize=10.3,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Azure DevOps",
"Lead time: created → completed\nCycle time: first In Progress → completed\n  only backlog types · Field criteria (P1 bug)\nCFD = WIP per column · Analytics tab = pass rate\nDashboards REST: team URL, 7.1-preview.3\nAgent.JobStatus + condition: always()\nNotify: 'A build fails' · service hook\n  run-state-changed (Failed)\nAudit stream → AzureDevOpsAuditing (preview)",fs=10.6)
box(6.2,7.0,5.5,4.1,"#24292f","GitHub",
"Projects insights: current chart =\n  X-axis + Group by + Y sum of number field\nHistorical chart: X-axis = Time (Burn up)\n  archived/deleted items not tracked\nActions Usage / Performance Metrics (UTC, CSV)\nworkflow_run completed: default branch only\nNotify: 'Only notify for failed workflows'\n  = runs YOU triggered · teams → webhooks\ngh project item-edit --field --value (2.97+)",fs=10.6)
box(0.3,2.75,11.4,3.95,"#4834d4","Azure Monitor: one table, one alert for both platforms",
"POST {endpoint}/dataCollectionRules/{immutableId}/streams/Custom-DevOpsRuns?api-version=2023-01-01 → 204\n"
"Custom table name ends in _CL · TimeGenerated required · transformKql normalises Failed/failure → failed\n"
"Log search alert: count 'Failures' > 0 every 15 min → action group (email / SMS / webhook / Logic App)\n"
"Price per rule by frequency (Central India): 15 min ₹46.45 · 5 min ₹139.36 · 1 min ₹278.73 /month\n"
"Ingestion: first 5 GB per billing account per month free · 31 days retention included\n"
"Daily cap stops collection AND alerts · workspace soft delete 14 days (--force to purge)\n"
"Dashboards with Grafana: free, KQL on Logs, Azure RBAC, no Grafana alerts\n"
"Recovery KQL: sort by Pipeline, TimeGenerated | next(Result) == 'succeeded' after 'failed'",fs=10.4)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (≈ ₹0 · only the alert rule costs ≈ ₹1.50/day · you run everything and the cleanup)",ha="center",fontsize=10.8,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"0: workspace (daily cap) → DevOpsRuns_CL → Direct DCR → identity · A: ADO work items → DevOps health\n"
"     dashboard → WIF service connection → telemetry pipeline → build-fails notification + service hook\n"
"B: public repo → project + Points → insights charts → OIDC env → CI + workflow_run telemetry\n"
"C: action group → 15-min alert for both platforms → KQL (failure rate, recovery) → Grafana dashboard",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
