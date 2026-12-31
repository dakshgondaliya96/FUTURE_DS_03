# Marketing Funnel Analysis
import pandas as pd
df = pd.read_csv("bank-additional-full.csv", sep=";")      # main data: 41,188 rows
old = pd.read_csv("bank-full.csv", sep=";")                # cross-check: 45,211 rows
print("Shape:", df.shape, "| Missing:", df.isna().sum().sum(), "| Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates().copy()
print("Unknown values:\n", (df == "unknown").sum()[lambda s: s > 0])
df["sub"] = (df.y == "yes").astype(int)

def t(col, d=df):
    g = d.groupby(col, observed=True)["sub"].agg(contacts="size", subs="sum", rate="mean")
    g["rate"] = (g.rate * 100).round(1); return g

# Funnel: contacted -> real conversation (>= 120 s, our assumption) -> subscribed
n = len(df)
print("\nContacted:", n, "| Subscribed:", df["sub"].sum(), f"({df['sub'].mean()*100:.2f}%)")
for cut in (60, 120, 180):
    talk = df[df.duration >= cut]
    print(f">= {cut}s: {len(talk)} ({len(talk)/n*100:.1f}%), subscribed {talk['sub'].sum()} ({talk['sub'].mean()*100:.1f}%)")

df["attempts"] = pd.cut(df.campaign, [0, 1, 2, 3, 5, 10, 100], labels=["1", "2", "3", "4-5", "6-10", "11+"])
df["age_group"] = pd.cut(df.age, [0, 29, 39, 49, 59, 120], labels=["<30", "30-39", "40-49", "50-59", "60+"])
for c in ["contact", "poutcome", "attempts", "month", "day_of_week", "job", "age_group"]:
    print("\n", t(c))

# Months in calendar order: the file is sorted by date (May 2008 to Nov 2010)
order = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}
m = df.month.map(order)
year = 2008 + (m.diff() < 0).cumsum()
df["year"] = year
print("\n", t("year"))
print("\n", t(["year", "month"]).to_string())
print("\n", t(["year", "contact"]))
print("\n", t(["contact", "month"]).to_string())

old["sub"] = (old.y == "yes").astype(int)
print("\nCross-check bank-full:", len(old), f"rate {old['sub'].mean()*100:.2f}%")
for c in ["contact", "poutcome", "housing"]:
    print(t(c, old))
g = t("campaign"); first3 = df[df.campaign <= 3]["sub"].mean()*100
print(f"\nCalls to clients with 4+ attempts: {(df.campaign>3).mean()*100:.1f}% of clients, "
      f"{df[df.campaign>3]['sub'].sum()/df['sub'].sum()*100:.1f}% of subscriptions, "
      f"{df[df.campaign>3].campaign.sum()/df.campaign.sum()*100:.1f}% of all calls")

# Charts
import matplotlib.pyplot as plt
talk = df[df.duration >= 120]
plt.figure(figsize=(8, 4.5))
bars = plt.barh(["Subscribed after conversation", "Conversation 2+ min", "Contacted"],
                [talk["sub"].sum(), len(talk), len(df)])
plt.bar_label(bars); plt.xlim(0, len(df) * 1.15); plt.title("Marketing funnel")
plt.tight_layout(); plt.savefig("funnel.png", dpi=150); plt.close()
ax = t("contact").rate.plot.bar(figsize=(6, 4.5), rot=0)
ax.bar_label(ax.containers[0], fmt="%.1f%%"); ax.set_title("Conversion by contact type"); ax.set_xlabel("")
plt.tight_layout(); plt.savefig("conversion_by_channel.png", dpi=150); plt.close()
