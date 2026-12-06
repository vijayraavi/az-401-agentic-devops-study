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
ax.text(6,14.6,"AZ-401  |  Day 13: Sensitive Information",ha="center",fontsize=20,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Key Vault in Pipelines & Actions · secrets/keys/certs · secure files · GitHub secrets/environments · leakage prevention · Sun 6 Dec 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=8.6,color="#dfe6e9")
tiles=[("AVOID","WIF / OIDC\nno stored creds","#636e72"),("CENTRALISE","Key Vault\n(RBAC default)","#e1a100"),("SCOPE","Secrets User\non one vault","#0984E3"),
       ("GATE","protected res. +\nenvironments","#e84393"),("INJECT","env: mapping\nnever argv","#00B894"),("MASK","setsecret /\n::add-mask::","#6C5CE7")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(tiles,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.45,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.08,t,ha="center",va="center",fontsize=10,weight="bold",color="white",linespacing=1.1)
    ax.text(x+0.825,12.45,s,ha="center",va="center",fontsize=8.6,color="white",linespacing=1.3)
ax.text(6,11.45,"Masking is best effort: substrings, transforms and JSON leak  ·  leaked? delete the log + ROTATE",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,7.0,5.5,4.1,"#0078D4","Azure Pipelines",
"KV-linked variable group: names only,\n  latest value at run time, secrets only\nAzureKeyVault@2: SecretsFilter, RunAsPreJob\nSecret vars: not auto-mapped → env:\n  issecret · isoutput · task.setsecret\nSecure files ≤ 10 MB · DownloadSecureFile@1\n  $(x.secureFilePath) · deleted at job end\nAuthorize per pipeline · approvals · branch ctl",fs=11.0)
box(6.2,7.0,5.5,4.1,"#24292f","GitHub Actions",
"Org → repo → environment: lowest wins\n  100 per repo/env · 48 KB each\nOrg/repo read at queue; env at job start\n  (after required reviewers approve)\nNot for forks · Dependabot · reusable (inherit)\nid-token: write → azure/login@v3\n  allow-no-subscriptions (vault-only role)\n::add-mask:: first → $GITHUB_ENV",fs=11.0)
box(0.3,2.75,11.4,3.95,"#4834d4","Key Vault · Leakage prevention · Agents",
"Objects: secret ≤ 25 KB · key (used through the vault) · certificate = key + secret (PFX via secret)\n"
"RBAC default from API 2026-02-01 (CLI 2.90+) · old API versions retire 27 Feb 2027 · Owner ≠ data access\n"
"Roles: Secrets User (pipelines) · Secrets Officer · Certificate User · Crypto User · Reader = metadata only\n"
"Soft delete always on, 7-90 days (set at creation) · purge protection irreversible · Standard ₹2.79/10K ops\n"
"Never echo / -o none · no pull_request_target + untrusted checkout · pin actions to SHA · env not ${{ }}\n"
"Push protection on by default for public repos · Actions log secret scanning (preview) · Day 14 deep dive\n"
"Copilot cloud agent: Agents secrets (since 8 May 2026) · COPILOT_MCP_* → MCP servers only · firewall\n"
"gh secret set NAME --env ENV  ·  gh secret list --app agents  ·  values sealed locally (libsodium)",fs=10.6)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.1,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.1,"Today's labs (≈₹0 · you run everything · cleanup: ADO/GitHub objects → RG → purge vault)",ha="center",fontsize=12.0,weight="bold",color="#FDCB6E")
ax.text(6,1.22,"A: ADO · Key Vault (RBAC, 7-day retention) + secret/key/cert → UAMI WIF SC → Secrets User\n"
"     → KV-linked variable group + AzureKeyVault@2 + secure file (PFX) → masking demo (setsecret, outputs)\n"
"B: GitHub · UAMI + FIC (environment) → env day13-secrets (reviewer) → repo vs env secret precedence\n"
"     → azure/login@v3 OIDC → az keyvault secret show → ::add-mask:: → $GITHUB_ENV · pitfalls demo",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
