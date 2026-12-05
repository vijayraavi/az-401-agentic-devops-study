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
ax.text(6,14.6,"AZ-401  |  Day 12: Authentication & Authorization",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"SP vs MI · WIF service connections · GitHub OIDC · GitHub App vs GITHUB_TOKEN vs PAT · ADO permissions · Sat 5 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=9.0,color="#dfe6e9")
tiles=[("IDENTITY","App reg or\nUAMI","#636e72"),("FIC","issuer + subject\n+ audience","#e1a100"),("TOKEN","ADO: SC OIDC\nGH: id-token","#0984E3"),
       ("EXCHANGE","Entra access\ntoken (no secret)","#e84393"),("RBAC","Reader / scoped\nrole on RG","#00B894"),("CHECKS","approvals +\nenvironments","#6C5CE7")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"audience api://AzureADTokenExchange  ·  max 20 FICs per identity  ·  mismatch = AADSTS700213",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Azure DevOps service connections",
"ARM + workload identity federation\n  app registration (auto: sub Owner) or MI\nIssuer: login.microsoftonline.com/<tid>/v2.0\n  vstoken issuer retires 1 Jul 2027 → convert\nAutomate: SC (Manual) → FIC → role\n  azurerm create = secret/cert only\nRoles: Reader · User · Creator · Admin\nAuthorize per pipeline · never 'grant all'",fs=11.4)
box(6.2,7.0,5.5,4.1,"#24292f","GitHub Actions OIDC",
"permissions: id-token: write\n  (+ contents: read; others become none)\nazure/login@v3 · client/tenant/sub IDs\nsub = repo:O/R:environment:NAME\nRepos created after 15 Jul 2026 (immutable):\n  repo:OWNER@ID/REPO@ID:...\nCopilot cloud agent: environment copilot\n  in copilot-setup-steps.yml",fs=11.4)
box(0.3,2.75,11.4,3.95,"#4834d4","Tokens · Permissions · Access levels",
"GITHUB_TOKEN: 1 repo, per job, ≤ 6 h · default read · its events don't trigger runs · copilot-requests: write\n"
"GitHub App: bot identity, no seat · 1-hour installation token · actions/create-github-app-token@v3 (scoped)\n"
"Fine-grained PAT: one owner, selected repos, ≤ 366 days · classic PAT = broad, last resort\n"
"ADO: Entra tokens (resource 499b84ac-…) > PATs · global PATs stop 27 Jan 2027 · leaked PATs auto-revoked\n"
"ADO access level = features (Stakeholder · Basic · Basic + Test Plans) · groups = permissions\n"
"Deny generally beats Allow · Not set = no grant · teams are groups · Git token repoV2/<proj>/<repo>\n"
"System.AccessToken: limit job authorization scope + protect repos in YAML pipelines\n"
"GitHub roles: Read · Triage · Write · Maintain · Admin · environment reviewers + secrets",fs=10.6)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (₹0 · you run everything · cleanup: SC → team/group → app → RG)",ha="center",fontsize=12.0,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: ADO · app reg (or UAMI) → WIF SC via CLI config → FIC → Reader on RG → per-pipeline authorization\n"
"     → AzureCLI@2 (write blocked = least privilege) · System.AccessToken · team + group + Deny Contribute\n"
"B: GitHub · UAMI + FIC (immutable sub, environment) → azure/login@v3 OIDC · GITHUB_TOKEN scopes\n"
"     → GitHub App token (create-github-app-token@v3) · fine-grained PAT (7 days, read-only)",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
