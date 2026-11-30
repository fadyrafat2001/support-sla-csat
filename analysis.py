"""SLA performance and CSAT for support tickets, recomputed from the raw sheets in Synthetic_Inputs.xlsx.

Same cleaning rules as Queries.pq: drop exact duplicate rows, treat CSAT 0 as missing, SLA status only for resolved tickets.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["svg.hashsalt"] = "fixed"
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SRC = ROOT / "Synthetic_Inputs.xlsx"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#1f4e79", "#e08a1e", "#9aa5b1"


def clean(ax, title, ylabel=""):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, format="svg")
    plt.close(fig)

raw = pd.read_excel(SRC, sheet_name="FactTickets")
cat = pd.read_excel(SRC, sheet_name="DimCategory").set_index("CategoryKey").CategoryName
ag = pd.read_excel(SRC, sheet_name="DimAgent").set_index("AgentKey")
f = raw.drop_duplicates().copy()
f.loc[f.CSATScore == 0, "CSATScore"] = pd.NA
f["CSATScore"] = pd.to_numeric(f.CSATScore)
f["Category"] = f.CategoryKey.map(cat)
f["Tier"] = f.AgentKey.map(ag.Tier)
f["Resolved"] = f.Status.eq("Resolved")
f["Met"] = f.Resolved & (f.ResolutionHours <= f.SLAHours)
f["Month"] = pd.to_datetime(f.OpenedDate).dt.strftime("%Y-%m")

res = f[f.Resolved]
assert len(raw) == 300 and len(f) == 297 and f.TicketID.is_unique
assert len(res) == 279 and res.Met.sum() == 226 and (~f.Resolved).sum() == 18
assert f.CSATScore.notna().sum() == 207 and round(f.CSATScore.mean(), 2) == 3.85

print(f"Resolved {len(res)} | met SLA {res.Met.sum()} ({res.Met.mean():.1%}) | open {(~f.Resolved).sum()}")
print("CSAT avg:", round(f.CSATScore.mean(), 2), "| met:", round(res[res.Met].CSATScore.mean(), 2), "| breached:", round(res[~res.Met].CSATScore.mean(), 2))


def sla(col):
    g = f.groupby(col).agg(Tickets=("TicketID", "count"), Resolved=("Resolved", "sum"), Met=("Met", "sum"), Avg_CSAT=("CSATScore", "mean"),
                           Avg_Resolution_h=("ResolutionHours", "mean"))
    g["SLA_Met_Pct"] = g.Met / g.Resolved.where(g.Resolved > 0) * 100
    return g.round(2)


for c in ["Category", "Priority", "Tier", "Month"]:
    g = sla(c); print("\n", g.to_string()); g.to_csv(ROOT / f"sla_by_{c.lower()}.csv")
bc = res.groupby(["Category", "Met"]).size().unstack(fill_value=0)
print("\nBilling breaches by priority\n", res[(res.Category == "Billing")].groupby("Priority").Met.agg(["count", "sum"]).to_string())
agent = f.merge(ag.AgentName, left_on="AgentKey", right_index=True).groupby("AgentName").agg(Resolved=("Resolved", "sum"), Met=("Met", "sum"), CSAT=("CSATScore", "mean"))
agent["SLA_Met_Pct"] = agent.Met / agent.Resolved * 100
print("\n", agent.sort_values("SLA_Met_Pct").round(1).to_string())

c = sla("Category").dropna(subset=["SLA_Met_Pct"]).sort_values("SLA_Met_Pct")
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4))
ax[0].barh(c.index, c.SLA_Met_Pct, color=[ORANGE if v < 80 else BLUE for v in c.SLA_Met_Pct])
for k, (v, n) in enumerate(zip(c.SLA_Met_Pct, c.Resolved)): ax[0].text(v, k, f" {v:.1f}% (n={int(n)})", va="center", fontsize=9)
ax[0].set_xlim(0, 120); clean(ax[0], "SLA met % by category (resolved tickets)")
vals = [res[res.Met].CSATScore.mean(), res[~res.Met].CSATScore.mean()]
ax[1].bar(["Met SLA", "Breached SLA"], vals, color=[BLUE, ORANGE])
for k, v in enumerate(vals): ax[1].text(k, v, f"{v:.2f}", ha="center", va="bottom")
ax[1].set_ylim(0, 5); clean(ax[1], "Average CSAT (1-5)")
save(fig, "sla_and_csat.svg")

m = sla("Month")
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.plot(m.index, m.SLA_Met_Pct, marker="o", color=BLUE); ax.set_ylim(0, 100)
for k, v in enumerate(m.SLA_Met_Pct): ax.text(k, v + 2, f"{v:.1f}", ha="center", fontsize=9)
clean(ax, "SLA met % by month opened")
save(fig, "sla_by_month.svg")
print("\nAll checks passed.")
