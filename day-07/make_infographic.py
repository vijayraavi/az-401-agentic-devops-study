import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(12, 15), dpi=150)
ax.set_xlim(0, 12); ax.set_ylim(0, 15); ax.axis("off")
fig.patch.set_facecolor("#0f1226")
def box(x,y,w,h,c,title,body,tc="white",fs=10.4):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.25",fc=c,ec="white",lw=1.5))
    ax.text(x+w/2,y+h-0.32,title,ha="center",va="top",fontsize=13,weight="bold",color=tc)
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.45)
ax.text(6,14.6,"AZ-401  |  Day 7: Testing Strategy & Quality Gates",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Pipelines · tests, results, coverage, gates, load · Mon 30 Nov 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=10.5,color="#dfe6e9")
stages=[("LOCAL","npm test\nCopilot /tests","#0984E3"),("UNIT","every PR\nJUnit XML","#00B894"),("INTEGR.","real HTTP\nsame job","#e17055"),("COVERAGE","c8 ≥ 80%\nCobertura","#6C5CE7"),("GATES","checks · reviewers\nrequired checks","#d63031"),("LOAD","Azure Load\nTesting · VUH","#e84393")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(stages,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.4,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.0,t,ha="center",fontsize=11.5,weight="bold",color="white")
    ax.text(x+0.825,12.5,s,ha="center",va="center",fontsize=9,color="white",linespacing=1.3)
ax.text(6,11.45,"Fail fast & cheap first → publish results even on failure → approve before you spend VUH",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,6.6,5.5,4.4,"#0078D4","Azure Pipelines (YAML)",
"PublishTestResults@2 (JUnit, NUnit, VSTest…)\n   condition: succeededOrFailed()\nPublishCodeCoverageResults@2 (v1 deprecated)\n   multistage tab fills after whole run\nDiff coverage: azurepipelines-coverage.yml\n   + status policy {pipeline}/codecoverage\nBuild validation policy (PR gate)\nEnvironment checks in UI/REST, NOT YAML\n   Approval timeout → stage skipped",fs=11)
box(6.2,6.6,5.5,4.4,"#24292f","GitHub Actions",
"No test tab: $GITHUB_STEP_SUMMARY,\n   annotations, upload-artifact@v7\nRuleset: required status check = job name\nEnvironment: required reviewers (≤ 6,\n   1 approval), wait timer, branch policy\nPro: reviewers only on PUBLIC repos\nEnv secrets released after approval\nazure/login@v3 OIDC (id-token: write)\nCode Quality coverage: Team/GHEC preview",fs=11)
box(0.3,2.7,11.4,3.6,"#4834d4","Azure Load Testing · Copilot · MCP",
"Config YAML v0.1: testType URL | JMX | Locust · engineInstances · failureCriteria · autoStop\nfailureCriteria: avg(response_time_ms) > 1000 · percentage(error) > 5 → run FAILED → pipeline fails\nazure/load-testing@v1 (GitHub) · AzureCLI@2 + az load test-run (ADO, WIF) · role Load Test Contributor\n$0.15/VUH · min per run 10 VUs × 10 min per engine ≈ 1.67 VUH ≈ ₹24 · no monthly fee\nCopilot: /tests · .github/instructions/*.instructions.md (applyTo) · cloud agent · Agent Merge\nMCP: ADO testplan_show_test_results_from_build_id · GitHub get_job_logs failed_only",fs=10.3)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.05,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.05,"Today's labs (≈ ₹50–80 total, Azure Load Testing runs only)",ha="center",fontsize=13,weight="bold",color="#FDCB6E")
ax.text(6,1.2,"A: local Node app · node:test JUnit + c8 coverage gate fails → Copilot /tests → passes\n"
"B: rg-az401-day7 · static website target · alt-az401-day7 · Locust test + fail criteria\n"
"C: ADO YAML: PublishTestResults/Coverage · env approval · WIF + az load · build validation\n"
"D: GitHub: job summary · env 'loadtest' reviewer · OIDC + azure/load-testing · ruleset   E: MCP",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
