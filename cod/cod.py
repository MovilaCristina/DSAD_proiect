import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import chi2
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import CCA

df = pd.read_csv('data/uaScoresDataFrame.csv')
print(f"Dimensiune initială: {df.shape}")
df = df.drop(columns=["Unnamed: 0"]).copy()

# df.info()
# df.describe().T

meta_cols = ["UA_Name", "UA_Country", "UA_Continent"]
num_cols = [c for c in df.columns if c not in meta_cols ]

df_meta = df[meta_cols].copy()
df_num = df[num_cols].copy()

print(f"Total NaN initial: {df_num.isna().sum().sum()}")
print(f"Randuri duplicate: {df.duplicated().sum()}")

# Prelucrare valorilor 0
valid_zero_cols = ['Venture Capital', 'Startups', 'Education'] # ramane 0

missing_zero_cols = [
    'Cost of Living', 'Commute', 'Economy',
    'Business Freedom', 'Leisure & Culture', 'Housing', 'Healthcare'
] #(inlocuim cu NaN, apoi inlocuine cu mediana)

df_num_clean = df_num.copy()
df_num_clean[missing_zero_cols] = df_num_clean[missing_zero_cols].replace(0, np.nan)

imputer = SimpleImputer(strategy='median')
df_num_clean[missing_zero_cols] = imputer.fit_transform(df_num_clean[missing_zero_cols])

# Standardizare date (medie=0, deviatie standard=1)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df_num_clean)
df_scaled = pd.DataFrame(X_scaled, columns=num_cols, index=df_num_clean.index)

# Verificare outlierilor (metoda IQR)
Q1 = df_num_clean.quantile(0.25)
Q3 = df_num_clean.quantile(0.75)
IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers_mask = (df_num_clean < lower_bound) | (df_num_clean > upper_bound)
outlier_counts = outliers_mask.sum().sort_values(ascending=False)

print("\nNumăr de outlieri (IQR) pe fiecare coloană:")
print(outlier_counts[outlier_counts > 0])

# primele 5 orașe cu cei mai multi outlieri
df_meta_check = df_meta.copy()
df_meta_check['Nr_Outlieri'] = outliers_mask.sum(axis=1)
print("\nTop orașe cu cei mai mulți outlieri:")
print(df_meta_check.sort_values(by='Nr_Outlieri', ascending=False).head(5))

# Calculam matricea de corelatie
corr_matrix = df_scaled.corr()

plt.figure(figsize=(12, 9))
sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".2f",
    cmap='coolwarm',
    center=0,
    square=True,
    linewidths=0.5,
    cbar_kws={"shrink": 0.8}
)
plt.title("Matricea de Corelație", fontsize=14)
plt.tight_layout()
plt.show()

# Extragem cele mai puternice perechi de corelatii
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
strong_corr = corr_matrix.where(mask).stack()
strong_corr = strong_corr[strong_corr.abs() > 0.6].sort_values(key=abs, ascending=False)

print("\nCele mai puternice corelații (|r| > 0.6):")
print(strong_corr.round(3))

# ================================

df_pca_input = df_scaled.drop(columns=['Taxation'])
pca_cols = df_pca_input.columns.tolist()

# Teste de adecvare: Bartlett, KMO
def bartlett_sphericity(data):
    n, p = data.shape
    corr = np.corrcoef(data, rowvar=False)
    det = np.linalg.det(corr)
    chi_sq = -(n - 1 - (2 * p + 5) / 6) * np.log(det)
    dof = p * (p - 1) / 2
    p_val = chi2.sf(chi_sq, dof)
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

chi_sq, dof, p_val = bartlett_sphericity(df_pca_input.values)
kmo_overall, kmo_vars = kmo_test(df_pca_input.values)

print(f"\nTestul Bartlett: chi2 = {chi_sq:.2f}, df = {dof:.0f}, p-value = {p_val:.4e}")
print(f"KMO global: {kmo_overall:.4f}")
kmo_df = pd.DataFrame({"Variabila": pca_cols, "KMO": kmo_vars}).sort_values("KMO")
print("\nKMO per variabila:\n", kmo_df.to_string(index=False))

# ACP
pca = PCA()
scores_pca = pca.fit_transform(df_pca_input)

eigenvalues = pca.explained_variance_
var_ratio = pca.explained_variance_ratio_
cum_var = np.cumsum(var_ratio)

pca_summary = pd.DataFrame({
    "Componenta": [f"PC{i+1}" for i in range(len(pca_cols))],
    "Valoare proprie": np.round(eigenvalues, 3),
    "Varianta (%)": np.round(var_ratio * 100, 2),
    "Varianta cumulata (%)": np.round(cum_var * 100, 2)
})
print("\nRezumat ACP:\n", pca_summary.head(7).to_string(index=False))

# Scree Plot (criteriile Cattell+Kaiser)
fig, ax1 = plt.subplots(figsize=(10, 5))
x_axis = range(1, len(pca_cols) + 1)

ax1.bar(x_axis, var_ratio * 100, alpha=0.7, color="steelblue", label="Varianța individuală (%)")
ax1.axhline(100 / len(pca_cols), color="darkgreen", linestyle=":", label="Criteriul Kaiser (λ=1)")
ax1.set_xlabel("Componenta principală")
ax1.set_ylabel("Varianța explicată (%)")
ax1.set_xticks(x_axis)

ax2 = ax1.twinx()
ax2.plot(x_axis, cum_var * 100, color="crimson", marker="o", label="Varianța cumulată (%)")
ax2.axhline(70, color="gray", linestyle="--", label="Prag 70%")
ax2.set_ylabel("Varianța cumulată (%)")

plt.title("Scree Plot — Varianța explicată de componentele principale")
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.85))
plt.tight_layout()
plt.show()

# Loadings (încărcături factoriale) pentru primele 2 componente 
loadings = pd.DataFrame(
    pca.components_[:2].T * np.sqrt(eigenvalues[:2]),
    columns=["PC1", "PC2"],
    index=pca_cols
)
print("\nCorelatii variabile – PC1/PC2:\n", loadings.round(3))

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

X_cols = [
    "Housing", "Cost of Living", "Startups", "Venture Capital",
    "Business Freedom", "Economy", "Taxation", "Internet Access"
]
Y_cols = [
    "Safety", "Healthcare", "Education", "Environmental Quality",
    "Commute", "Travel Connectivity", "Leisure & Culture", "Tolerance", "Outdoors"
]

# Standardizare pe datele curate (df_num_clean)
X_std = StandardScaler().fit_transform(df_num_clean[X_cols])
Y_std = StandardScaler().fit_transform(df_num_clean[Y_cols])

n, p = X_std.shape  
q = Y_std.shape[1] 
k_max = min(p, q)   

# CCA
cca = CCA(n_components=k_max, scale=False) 
X_c, Y_c = cca.fit_transform(X_std, Y_std)

# Corelațiile canonice (r) pentru fiecare pereche
can_corrs = np.array([np.corrcoef(X_c[:, i], Y_c[:, i])[0, 1] for i in range(k_max)])

# Test de semnificatie: Wilks' Lambda (aproximarea Bartlett chi-square)
results = []
m = n - 1 - 0.5 * (p + q + 1)
for i in range(k_max):
    wilks = np.prod(1 - can_corrs[i:]**2)
    chi_sq_stat = -m * np.log(wilks)
    df_chi = (p - i) * (q - i)
    p_val = chi2.sf(chi_sq_stat, df_chi)
    results.append({
        'Pereche': f'CC{i+1}',
        'r_canonic': can_corrs[i],
        'r2_canonic': can_corrs[i]**2,
        'Wilks_Lambda': wilks,
        'Chi2': chi_sq_stat,
        'df': df_chi,
        'p_value': p_val
    })

res_df = pd.DataFrame(results)
print("\nRezultate CCA & Testul Wilks Lambda")
print(res_df.to_string(index=False))

# Incarcarile canonice (corelatiile variabilelor originale cu variatele proprii)
X_loadings = np.corrcoef(X_std.T, X_c.T)[:p, p:]
Y_loadings = np.corrcoef(Y_std.T, Y_c.T)[:q, q:]

print("\nIncarcari canonice - Set X (primele 3)")
print(pd.DataFrame(X_loadings[:, :3], index=X_cols, columns=['CV1', 'U2', 'U3']).round(3))

print("\nIncarcari canonice - Set Y (primele 3)")
print(pd.DataFrame(Y_loadings[:, :3], index=Y_cols, columns=['V1', 'V2', 'V3']).round(3))

# Indicele de redundanta (varianta dintr-un set explicata de celalalt set)
X_var_exp = (X_loadings**2).mean(axis=0)
Y_var_exp = (Y_loadings**2).mean(axis=0)
X_red = X_var_exp * (can_corrs**2)
Y_red = Y_var_exp * (can_corrs**2)

red_df = pd.DataFrame({
    'Pereche': [f'CC{i+1}' for i in range(k_max)],
    'Var_X_de_U_%': X_var_exp * 100,
    'Redundanta_X_de_V_%': X_red * 100,
    'Var_Y_de_V_%': Y_var_exp * 100,
    'Redundanta_Y_de_U_%': Y_red * 100
})
print("\nIndicele de Redundanta (primele 4 perechi)")
print(red_df.head(4).round(2).to_string(index=False))
print(f"\nTotal redundanta X explicată de Y: {X_red.sum()*100:.2f}%")
print(f"Total redundanta Y explicată de X: {Y_red.sum()*100:.2f}%")

# Grafic corelatiile canonice (r) pentru fiecare pereche
plt.figure(figsize=(9, 5))
plt.bar(res_df["Pereche"], res_df["r_canonic"], color="steelblue", alpha=0.8)
plt.ylim(0, 1)
plt.xlabel("Perechea canonică")
plt.ylabel("Corelație canonică (r)")
plt.title("Corelațiile canonice între setul X (Profil economic) și setul Y (Calitatea vieții)")

for i, v in enumerate(res_df["r_canonic"]):
    plt.text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=9)

plt.tight_layout()
plt.show()

# Grafic prima pereche canonică (CV1_X vs CV1_Y) cu dreapta de regresie
plt.figure(figsize=(9, 6))
sns.regplot(
    x=X_c[:, 0],
    y=Y_c[:, 0],
    scatter_kws={"alpha": 0.6},
    line_kws={"color": "crimson"}
)
plt.xlabel("Variabila canonică CV1 — Profil economic (X)")
plt.ylabel("Variabila canonică CV1 — Calitatea vieții (Y)")
plt.title(f"Prima pereche canonică CCA (r = {can_corrs[0]:.3f}, R² = {can_corrs[0]**2:.3f})")
plt.tight_layout()
plt.show()
