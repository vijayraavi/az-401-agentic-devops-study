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
    ax.text(x+0.2,y+h-0.85,body,ha="left",va="top",fontsize=fs,color=tc,linespacing=1.6)
ax.text(6,14.6,"AZ-401  |  Day 14: Security & Compliance Scanning",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"GHAS · GHAzDO · Dependabot · dependency review · Copilot Autofix · Defender for Cloud DevOps · Mon 7 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=8.6,color="#dfe6e9")
tiles=[("PREVENT","push protection\nPR status checks","#d63031"),("SECRETS","secret scanning\n+ history scan","#e1a100"),("DEPS","Dependabot /\ndep. scanning","#0984E3"),
       ("CODE","CodeQL default\nor advanced","#e84393"),("FIX","Copilot Autofix\nsecurity updates","#00B894"),("GOVERN","Defender for\nCloud DevOps","#6C5CE7")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"Secret Protection $19 · Code Security $30 per active committer/month (GitHub & GHAzDO)  ·  public GitHub repos: free",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#24292f","GitHub (GHAS)",
"Push protection: new pushes, CLI/web/API/MCP\n  bypass: tests/false pos. → closed, later → open\nCodeQL default setup (REST default-setup)\n  advanced = codeql-action@v4 workflow\nSARIF: upload-sarif@v4 + category\nCopilot Autofix: free on public repos\nDependabot alerts + security updates: all plans\ndependency-review-action@v5 = PR gate",fs=11.0)
box(6.2,7.0,5.5,4.1,"#0078D4","Azure DevOps (GHAzDO)",
"Enable: repo / project / org (+ auto-enable new)\n  active committer = push in last 90 days\nSecrets: push protection + history scan\n  bypass: skip-secret-scanning:true\nDependency-Scanning@1 or default injection\nCodeQL default: no Go/Swift → Init→build→Analyze\nPublish@1 for third-party SARIF\nPR check: NewHighAndCritical vs AllHighAndCritical",fs=11.0)
box(0.3,2.75,11.4,3.95,"#4834d4","Defender for Cloud DevOps security · Agents",
"Environment settings → Add environment → Azure DevOps / GitHub / GitLab · Microsoft.Security/securityConnectors\n"
"ADO: PCA + Basic access + 'Third-party application access via OAuth' On · Azure Contributor / Security Admin\n"
"GitHub: Organization Owner · installs GitHub App · connector name ≤ 20 chars · discovery up to 8 h\n"
"Regions: Central/East US, W/N Europe, UK South, Sweden C., Canada C., Australia E., East Asia (no India)\n"
"Foundational CSPM (free): inventory + posture recs · secrets/OSS findings need GHAzDO/GHAS\n"
"Defender CSPM (paid): attack paths · code-to-cloud · PR annotations · cloud security explorer\n"
"Copilot cloud agent: CodeQL + advisory DB + secret scanning on its own changes (no GHAS license)\n"
"GitHub MCP server: run_secret_scanning (secret_protection toolset) · Autofix in ADO = preview",fs=10.6)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (B + C ≈ ₹0 · A is paid ≈ ₹150/day for 1 committer on both products · you run everything)",ha="center",fontsize=12.0,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A (optional): ADO · billing gate → enable GHAzDO → push protection → CodeQL + deps + Bandit SARIF\n"
"     pipeline → alerts via REST → NewHighAndCritical PR check · disable products to stop billing\n"
"B: public GitHub repo · REST enable → GH013 push block (dummy token) → CodeQL + Autofix PR\n"
"     → Bandit SARIF → Dependabot → dependency review fails PyYAML 5.3.1 · C: Defender ADO connector",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
