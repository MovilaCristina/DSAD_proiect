import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import chi2
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import CCA

df = pd.read_csv('Proiect/data/uaScoresDataFrame.csv')
# print(df.head())

print("Numar observatii:", df.shape[0])
print("Numar variabile:", df.shape[1])

# df.info()
# df.describe().T

print("\nTotal valori lipsa:", df.isnull().sum().sum())
print("Numar randuri duplicate:", df.duplicated().sum())

# Separ variabile
meta_cols = ["UA_Name", "UA_Country", "UA_Continent"]
num_cols = [c for c in df.columns if c not in meta_cols + ["Unnamed: 0","Taxation"]]

df_num = df[num_cols].copy()

# Verificare outlierilor prin metoda IQR
for col in num_cols:
    Q1, Q3 = df_num[col].quantile([0.25, 0.75])
    IQR = Q3 - Q1
    outliers = ((df_num[col] < Q1 - 1.5 * IQR) | (df_num[col] > Q3 + 1.5 * IQR)).sum()
    if outliers > 0:
        print(f"  {col}: {outliers} outlieri")

# Standardizare date (medie=0, deviatie standard=1)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df_num)
df_scaled = pd.DataFrame(X_scaled, columns=num_cols)

# Calculam matricea de corelatie
correlation_matrix = df_num.corr()
# print(correlation_matrix)

plt.figure(figsize=(12, 10))
sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap='coolwarm',
    fmt='.2f',
    linewidths=0.5,
    vmin=-1,
    vmax=1,
    center=0
)

plt.title('Matricea de corelatie')
plt.tight_layout()
plt.show()

# ================================

# Teste de adecvare: Bartlett, KMO
def bartlett_sphericity(data):
    n, p = data.shape
    corr = np.corrcoef(data, rowvar=False)
    det = np.linalg.det(corr)
    chi_sq = -(n - 1 - (2 * p + 5) / 6) * np.log(det)
    dof = p * (p - 1) / 2
    p_val = 1 - chi2.cdf(chi_sq, dof)
    return chi_sq, dof, p_val

def kmo_test(data):
    corr = np.corrcoef(data, rowvar=False)
    inv_corr = np.linalg.inv(corr)
    d = np.diag(1.0 / np.sqrt(np.diag(inv_corr)))
    pcorr = -d @ inv_corr @ d
    np.fill_diagonal(corr, 0)
    np.fill_diagonal(pcorr, 0)
    corr_sq, pcorr_sq = corr**2, pcorr**2
    kmo_overall = corr_sq.sum() / (corr_sq.sum() + pcorr_sq.sum())
    kmo_per_var = corr_sq.sum(axis=0) / (corr_sq.sum(axis=0) + pcorr_sq.sum(axis=0))
    return kmo_overall, kmo_per_var

chi_sq, dof, p_val = bartlett_sphericity(df_num.values)
kmo_overall, kmo_vars = kmo_test(df_num.values)

print(f"\nTestul Bartlett: chi2 = {chi_sq:.2f}, df = {dof:.0f}, p-value = {p_val:.4e}")
print(f"KMO global: {kmo_overall:.4f}")
kmo_df = pd.DataFrame({"Variabila": num_cols, "KMO": kmo_vars}).sort_values("KMO")
print("\nKMO per variabila:\n", kmo_df.to_string(index=False))

# Rulare ACP
pca = PCA()
scores_pca = pca.fit_transform(X_scaled)

eigenvalues = pca.explained_variance_
var_ratio = pca.explained_variance_ratio_
cum_var = np.cumsum(var_ratio)

pca_summary = pd.DataFrame({
    "Componenta": [f"PC{i+1}" for i in range(len(num_cols))],
    "Valoare proprie": np.round(eigenvalues, 3),
    "Varianta (%)": np.round(var_ratio * 100, 2),
    "Varianta cumulata (%)": np.round(cum_var * 100, 2)
})
print("\nRezumat ACP:\n", pca_summary.head(7).to_string(index=False))

# Scree Plot (Criteriul Cattell+Kaiser)
fig, ax1 = plt.subplots(figsize=(10, 5))
x_axis = range(1, len(num_cols) + 1)

ax1.bar(x_axis, var_ratio * 100, alpha=0.7, color="steelblue", label="Varianta individuala (%)")
ax1.set_xlabel("Componenta principală")
ax1.set_ylabel("Varianta explicata (%)")
ax1.set_xticks(x_axis)

ax2 = ax1.twinx()
ax2.plot(x_axis, cum_var * 100, color="crimson", marker="o", label="Varianta cumulata (%)")
ax2.axhline(70, color="gray", linestyle="--", label="Prag 70%")
ax2.set_ylabel("Varianta cumulata (%)")

plt.title("Scree Plot — Varianta explicata de componentele principale")
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.85))
plt.tight_layout()
plt.show()

# Loadings (încărcături factoriale) pentru primele 2 componente ???????????????????????????????????????????/
loadings = pd.DataFrame(
    pca.components_[:2].T * np.sqrt(eigenvalues[:2]),
    columns=["PC1", "PC2"],
    index=num_cols
)
print("\nCorelatii variabile – PC1/PC2):\n", loadings.round(3))

# Cercul corelatiilor (Biplot variabile)
plt.figure(figsize=(8, 8))
circle = plt.Circle((0, 0), 1, fill=False, color="gray", linestyle="--")
plt.gca().add_patch(circle)
for var in loadings.index:
    x, y = loadings.loc[var, "PC1"], loadings.loc[var, "PC2"]
    plt.arrow(0, 0, x, y, head_width=0.03, color="navy", alpha=0.7)
    plt.text(x * 1.08, y * 1.08, var, fontsize=9, ha="center", va="center")
plt.xlim(-1.15, 1.15)
plt.ylim(-1.15, 1.15)
plt.axhline(0, color="black", linewidth=0.5)
plt.axvline(0, color="black", linewidth=0.5)
plt.xlabel(f"PC1 ({var_ratio[0]*100:.1f}%)")
plt.ylabel(f"PC2 ({var_ratio[1]*100:.1f}%)")
plt.title("Cercul corelatiilor (ACP: PC1 vs PC2)")
plt.tight_layout()
plt.show()

# Scatter orase pe PC1 si PC2 colorate dupa continent
plt.figure(figsize=(10, 7))
sns.scatterplot(x=scores_pca[:, 0], y=scores_pca[:, 1], hue=df["UA_Continent"], alpha=0.8, s=60)
plt.xlabel(f"PC1 ({var_ratio[0]*100:.1f}%)")
plt.ylabel(f"PC2 ({var_ratio[1]*100:.1f}%)")
plt.title("Proiectia oraselor in planul principal PC1–PC2")
plt.legend(title="Continent", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.show()

# ================================

# Definire 2 seturi tematice
X_cols = [
    "Housing", "Cost of Living", "Startups", "Venture Capital",
    "Business Freedom", "Economy", "Taxation", "Internet Access"
]
Y_cols = [
    "Safety", "Healthcare", "Education", "Environmental Quality",
    "Commute", "Travel Connectivity", "Leisure & Culture", "Tolerance", "Outdoors"
]

X_std = StandardScaler().fit_transform(df[X_cols])
Y_std = StandardScaler().fit_transform(df[Y_cols])

# Rularea CCA
n_comp = min(len(X_cols), len(Y_cols))
cca = CCA(n_components=n_comp)
X_c, Y_c = cca.fit_transform(X_std, Y_std)

# Corelatiile canonice
canon_corrs = np.array([np.corrcoef(X_c[:, i], Y_c[:, i])[0, 1] for i in range(n_comp)])

# Testul de semnificatie Wilks' Lambda (aproximare Bartlett)
n = len(df)
p, q = len(X_cols), len(Y_cols)
wilks_results = []
for k in range(n_comp):
    lam = np.prod(1 - canon_corrs[k:]**2)
    chi2_stat = -(n - 1 - 0.5 * (p + q + 1)) * np.log(lam)
    dof_w = (p - k) * (q - k)
    p_value = 1 - chi2.cdf(chi2_stat, dof_w)
    wilks_results.append({
        "Pereche": f"CV{k+1}–CV{n_comp}",
        "r_canonic": round(canon_corrs[k], 4),
        "R^2": round(canon_corrs[k]**2, 4),
        "Wilks_Lambda": round(lam, 4),
        "chi2": round(chi2_stat, 2),
        "df": dof_w,
        "p_value": f"{p_value:.4e}"
    })

print("\nRezultate CCA și Testul Wilks' Lambda:")
print(pd.DataFrame(wilks_results).to_string(index=False))

# Canonical Loadings (corelatiile dintre variabile si variabilele canonice CV1, CV2)
X_loadings = pd.DataFrame(
    np.corrcoef(X_std.T, X_c[:, :2].T)[:p, p:],
    index=X_cols, columns=["CV1_X", "CV2_X"]
)
Y_loadings = pd.DataFrame(
    np.corrcoef(Y_std.T, Y_c[:, :2].T)[:q, q:],
    index=Y_cols, columns=["CV1_Y", "CV2_Y"]
)
print("\nCanonical Loadings — Setul X (Economie & Business):\n", X_loadings.round(3))
print("\nCanonical Loadings — Setul Y (Calitatea Vieții & Social):\n", Y_loadings.round(3))

# Grafic: Prima pereche canonica (CV1_X vs CV1_Y)
plt.figure(figsize=(9, 6))
sns.regplot(x=X_c[:, 0], y=Y_c[:, 0], scatter_kws={"alpha": 0.6}, line_kws={"color": "crimson"})
plt.xlabel("Variabila canonică CV1 — Economie & Business (X)")
plt.ylabel("Variabila canonică CV1 — Calitatea vieții & Social (Y)")
plt.title(f"Prima pereche canonică CCA (r = {canon_corrs[0]:.3f}, R² = {canon_corrs[0]**2:.3f})")
plt.tight_layout()
plt.show()