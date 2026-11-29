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
ax.text(6,14.6,"AZ-401  |  Day 6: Packages, Feeds, Views & Versioning",ha="center",fontsize=21,weight="bold",color="#FDCB6E")
ax.text(6,14.1,"Domain 3 · Build & release pipelines (35–40%) · Sun 29 Nov 2026 · Exam Sun 13 Dec, 1:30 PM IST",ha="center",fontsize=10.5,color="#dfe6e9")
stages=[("TOOLS","Artifacts vs\nGitHub Packages","#0984E3"),("FEEDS","4 roles\nCI → Contributor","#00B894"),("VIEWS","@Local → @Release\none-way promote","#e17055"),("UPSTREAM","npmjs · nuget.org\nsaved + immutable","#6C5CE7"),("VERSION","SemVer · CalVer\ncounter() · tags","#d63031"),("RETAIN","feed policy\nviews exempt","#e84393")]
xs=[0.3,2.25,4.2,6.15,8.1,10.05]
for (t,s,c),x in zip(stages,xs):
    ax.add_patch(FancyBboxPatch((x,12.0),1.65,1.4,boxstyle="round,pad=0.05,rounding_size=0.3",fc=c,ec="white",lw=1.5))
    ax.text(x+0.825,13.0,t,ha="center",fontsize=11.5,weight="bold",color="white")
    ax.text(x+0.825,12.5,s,ha="center",va="center",fontsize=9,color="white",linespacing=1.3)
ax.text(6,11.45,"One version per run → publish to @Local → test → PROMOTE to @Release (never rebuild)",ha="center",fontsize=10.5,color="#FDCB6E",style="italic")
box(0.3,6.6,5.5,4.4,"#0078D4","Azure Artifacts + Azure Pipelines",
"Feed: project or org scope · 2 GiB free/org\nReader < Collaborator < Contributor < Owner\nBuild Service = Collaborator → grant Contributor\nPublish only to @Local · promote = Contributor\nUpstreams: one feed in .npmrc / nuget.config\n   custom upstream = npm only · 3–6 h delay\nnpmAuthenticate@0 · NuGetAuthenticate@1\nUniversal Packages ≤ 4 TiB · no +build\nRecycle bin 30 days (still billed)",fs=11)
box(6.2,6.6,5.5,4.4,"#24292f","GitHub Packages + Actions",
"npm must be scoped: @owner/pkg\nnpm.pkg.github.com · no views, no upstreams\npermissions: packages: write (GITHUB_TOKEN)\nDevelopers: PAT (classic) read/write:packages\nrepository field → linked, inherits repo perms\nNew packages private · public = free\nupload-artifact@v7 retention-days\nactions/attest@v4 → SLSA Build L2\n   (free on public repos)",fs=11)
box(0.3,2.7,11.4,3.6,"#4834d4","Versioning & retention",
"SemVer MAJOR.MINOR.PATCH-pre+build · 1.0.0-alpha < -beta < -rc.1 < 1.0.0 · +build ignored · no leading zeros\nCalVer YYYY.M.D says WHEN · keep it unpadded (npm turns 2026.11.09 into 2026.11.9) · 26.04 invalid\nnpm 11: prerelease publish needs --tag next · versions immutable even after delete\nADO name: \\$(Date:yyyyMMdd).\\$(Rev:r) (UTC) · counter('\\$(major).\\$(minor)', 0) · publish:/download: artifacts\nRun retention is project-level and does NOT cover feed packages · feed policy: max versions AND not downloaded\nGitHub: artifacts/logs 90 days default (public 1–90, private 1–400) · packages restorable 30 days",fs=10.3)
ax.add_patch(FancyBboxPatch((0.3,0.35),11.4,2.05,boxstyle="round,pad=0.08,rounding_size=0.25",fc="#2d3436",ec="#FDCB6E",lw=2))
ax.text(6,2.05,"Today's lab (≈ ₹0, no Azure resources)",ha="center",fontsize=13,weight="bold",color="#FDCB6E")
ax.text(6,1.2,"A: local npm package · npm test/pack · npm version SemVer vs CalVer\n"
"B: feed az401-day6-feed · Contributor for build service · YAML pipeline → @Local · promote @Release · Universal · retention\n"
"C: GitHub Actions → @vijayraavi/az401-greet on GitHub Packages · attestation · run artifact download\n"
"D: MCP prompts (pipelines_artifact, actions_get) · cleanup deletes only what the labs created",ha="center",va="center",fontsize=9.4,color="white",linespacing=1.5)
plt.savefig("infographic.png",bbox_inches="tight",facecolor=fig.get_facecolor())
