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
ax.text(6,15.1,"AZ-401  |  Day 16: AI agents for operations & distributed tracing",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.6,"SRE Agent · Copilot Observability Agent · App Insights traces · CPU/mem/disk/net · Copilot agent logs · KQL + NL · Wed 9 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=8.4,color="#dfe6e9")
# incident loop tiles
tiles=[("ALERT","Azure Monitor\nSev0-Sev4","#d63031"),("PLAN","response plan\n→ custom agent","#e1a100"),("INVESTIGATE","code · KQL logs\nAzure resources","#0984e3"),
       ("APPROVE","Review mode:\nSRE Agent Admin","#6C5CE7"),("RESOLVE","mitigate +\nGitHub issue/PR","#00B894"),("AUDIT","customEvents\nApprovalDecision","#636e72")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.45),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.53,t,ha="center",va="center",fontsize=9.6,weight="bold",color="white")
    ax.text(x+0.825,12.9,s,ha="center",va="center",fontsize=8.3,color="white",linespacing=1.3)
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x+1.72,13.17),(x+1.93,13.17),arrowstyle="-|>",mutation_scale=14,color="#FDCB6E",lw=2))
ax.text(6,11.95,"SRE Agent: response plans default to AUTONOMOUS · Stop ≠ stop billing (always-on 4 AAU/h) · only DELETE stops it",ha="center",fontsize=10.2,color="#FDCB6E",style="italic")
box(0.3,7.55,5.5,4.05,"#e17055","Azure AI ops agents",
"Azure Copilot chat: free, NL → example KQL\nObservability Agent (GA): Logs button,\n  alert Investigate · no resource needed\n  deep investigation: 6 stages · AAC billed\n  resource (preview) only for autonomous ops:\n  Monitoring Contributor + AMW same region\nSRE Agent (GA): Owner or Contrib + UAA\n  UAMI · RG Reader level · region fixed\n  ₹10.59/AAU Central India ≈ ₹42/h always-on",fs=10.2)
box(6.2,7.55,5.5,4.05,"#0984e3","Distributed tracing (App Insights)",
"operation_Id = W3C trace-id (whole operation)\nid = span · operation_ParentId = parent span\ncallee request parent = caller dependency id\nOTEL_SERVICE_NAME → cloud role name (map node)\nservice.instance.id → cloud role instance\nrequests ↔ AppRequests · duration ↔ DurationMs\nMicrosoft OpenTelemetry Distro 1.6.0 (Python)\n  init BEFORE importing Flask / requests\nApp map · end-to-end transaction · traces (prev.)",fs=10.2)
box(0.3,3.3,5.5,3.95,"#00b894","CPU · memory · disk · network",
"Host (no agent): Percentage CPU,\n  Available Memory Bytes, Disk Write Bytes,\n  Network In/Out Total, CPU Credits Remaining\nGuest (AMA): OTel metrics → PromQL (free set)\n  or InsightsMetrics (vm.azm.ms) → KQL\nApp process: AppPerformanceCounters\n  % Processor Time · Private Bytes · IO Bytes\naz monitor metrics list --interval 5m",fs=10.2)
box(6.2,3.3,5.5,3.95,"#24292f","GitHub Copilot agent logs",
"Session logs: Agents tab · agents panel\ngh agent-task create -F task.md --follow\ngh agent-task view <PR> --log (gh 2.80+)\nCommits: Copilot + you, signed, link to session\nCI waits: 'Approve and run workflows'\nStop ends run · archive, can't delete\nHooks: .github/hooks/*.json on default branch\nEnterprise: audit actor:Copilot + streaming",fs=10.2)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.65,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.68,"KQL in five moves  +  today's labs (≈ ₹0-₹5; SRE Agent hands-on optional; you run everything and the cleanup)",ha="center",fontsize=10.0,weight="bold",color="#FDCB6E")
ax.text(6,1.62,"union requests, dependencies | where operation_Id == op  ·  dependencies | join requests on $left.id == $right.operation_ParentId\n"
"summarize countif(success == false), percentile(duration, 95) by cloud_RoleName  ·  make-series … step 5m | series_decompose_anomalies()\n"
"0: workspace + App Insights + Monitoring Reader identity + 2-role OTel app · A: ADO WIF pipeline with KQL gate (app-insights query)\n"
"B: GitHub OIDC trace gate (log-analytics query) + Copilot cloud agent session logs · C: KQL drills + NL + optional VM metrics\n"
"D: SRE Agent docs-first; optional same-day agent in Review mode → investigate → audit → DELETE",ha="center",va="center",fontsize=8.2,color="white",linespacing=1.6)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
