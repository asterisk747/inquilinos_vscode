"""EDA de inquilinos que buscan compañero de departamento (Práctica 2).

Uso: python eda_inquilinos.py
Lee ds_inquilinos_ruido.csv, limpia los datos, imprime los resultados de las
20 preguntas y guarda las gráficas en la carpeta figuras/.
"""
import os

import matplotlib
matplotlib.use("Agg")  # guardar gráficas sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Mostrar todas las columnas al imprimir una tabla
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

os.makedirs("figuras", exist_ok=True)


def guardar(nombre):
    """Guarda la gráfica actual en figuras/ y la cierra."""
    plt.savefig(os.path.join("figuras", nombre), dpi=150, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------- Carga
inquilinos = pd.read_csv("ds_inquilinos_ruido.csv", encoding="utf-8")
print(inquilinos.head())

# ---------------------------------------------------------------- [A] Conocer los datos
# Pregunta 1: tamaño y tipos
print("\n== Pregunta 1 ==")
print(inquilinos.shape)
inquilinos.info()

renta = inquilinos["presupuesto_renta"]
convertida = pd.to_numeric(renta, errors="coerce")
no_numericos = renta[renta.notna() & convertida.isna()]
print(f"Valores que no se pueden convertir a número: {len(no_numericos)}")

# Pregunta 2: nombres de columna
print("\n== Pregunta 2 ==")
# Comparamos los nombre de las columnas al quitarle los espacios del inicio y el final contra el nombre original
con_problemas = [nombre for nombre in inquilinos.columns if nombre != nombre.strip().lower()]
for nombre in con_problemas:
    print(repr(nombre))

inquilinos.columns = inquilinos.columns.str.strip().str.lower()
print(inquilinos.columns.tolist())

# Pregunta 3: faltantes reales
print("\n== Pregunta 3 ==")
faltantes = inquilinos.isna().sum()
tabla_faltantes = pd.DataFrame({
    "faltantes": faltantes,
    "porcentaje": (faltantes / len(inquilinos) * 100).round(2),
}).sort_values("faltantes", ascending=False)
print(tabla_faltantes)

columna = faltantes.idxmax()
print(f"{columna}: {faltantes[columna]} faltantes ({faltantes[columna] / len(inquilinos):.2%})")

# Pregunta 4: faltantes disfrazados
print("\n== Pregunta 4 ==")
columnas_texto = inquilinos.select_dtypes(exclude="number").columns.drop("presupuesto_renta")
for columna in columnas_texto:
    print(f"{columna}: {inquilinos[columna].dropna().unique().tolist()}")

DISFRAZADOS = ["?", "-", "sin dato"]

# Cuántas veces aparece cada texto en cada columna
conteo = pd.DataFrame({valor: (inquilinos == valor).sum() for valor in DISFRAZADOS})
conteo = conteo[conteo.sum(axis=1) > 0]  # solo las columnas afectadas
conteo["total"] = conteo.sum(axis=1)
conteo.loc["total"] = conteo.sum()
print(conteo)

antes = inquilinos.isna().sum().sum()
inquilinos = inquilinos.replace(DISFRAZADOS, np.nan)
despues = inquilinos.isna().sum().sum()
print(f"Faltantes antes:   {antes:,}")
print(f"Faltantes después: {despues:,}")

# Pregunta 5: duplicados
print("\n== Pregunta 5 ==")
duplicadas = inquilinos.duplicated().sum()
print(f"Filas duplicadas exactamente: {duplicadas}")

sin_duplicados = inquilinos.drop_duplicates()
apariciones = sin_duplicados["id_inquilino"].value_counts()
repetidos = apariciones[apariciones > 1]
print(f"Registros donde el id_inquilino se repite pero los datos no son idénticos: {len(repetidos)}")

# ---------------------------------------------------------------- [B] Limpieza
# Pregunta 6: textos inconsistentes
print("\n== Pregunta 6 ==")
SIN_ACENTOS = str.maketrans("áéíóúü", "aeiouu")

columnas_texto = inquilinos.select_dtypes(exclude="number").columns

problemas = {}
for columna in columnas_texto:
    s = inquilinos[columna].dropna()
    problemas[columna] = {
        "mayúsculas": (s != s.str.lower()).sum(),
        "espacios sobrantes": (s != s.str.strip()).sum(),
        "acentos": (s.str.lower() != s.str.lower().str.translate(SIN_ACENTOS)).sum(),
        "codificación": s.str.contains("√").sum(),
    }

problemas = pd.DataFrame(problemas).T
problemas = problemas[problemas.sum(axis=1) > 0]  # solo las columnas con problemas
problemas.loc["total"] = problemas.sum()
print(problemas)

for columna in columnas_texto:
    inquilinos[columna] = (
        inquilinos[columna]
        .str.replace("ma√±ana", "mañana")
        .str.strip()
        .str.lower()
        .str.translate(SIN_ACENTOS)
    )

# Verificación de los valores unicos por columna después de la transformación
# Omitimos la columna presupuesto_renta ya que esta aún no la tratamos y no presenta
# las inconsistencias que se trataron hasta ahora
for columna in columnas_texto.drop("presupuesto_renta"):
    print(f"{columna}: {inquilinos[columna].dropna().unique().tolist()}")

# Pregunta 7: valores fuera de catálogo
print("\n== Pregunta 7 ==")
SI_NO = ["si", "no"]

CATALOGOS = {
    "horario": ["mañana", "noche"],
    "ritmo": ["madrugador", "nocturno"],
    "nivel_educativo": ["primaria", "secundaria", "universitaria", "maestria"],
    "mascotas": ["con mascotas", "sin mascotas"],
    "comida": ["cocinar", "pedir comida"],
    "orden": ["ordenada", "relajada"],
    "musica_tipo": ["reggaeton", "pop", "rock", "clasica", "salsa"],
    "plan_perfecto": ["casa", "salir"],
}
for columna in ["animacion", "cine", "leer", "deporte", "dieta", "fumador", "visitas", "musica_alta", "instrumento"]:
    CATALOGOS[columna] = SI_NO

for columna, catalogo in CATALOGOS.items():
    valores = inquilinos[columna].dropna()
    fuera = valores[~valores.isin(catalogo)].value_counts()
    if not fuera.empty:
        print(f"{columna}: {fuera.to_dict()}")

inquilinos["musica_tipo"] = inquilinos["musica_tipo"].replace("regueton", "reggaeton")
print(inquilinos["musica_tipo"].value_counts(dropna=False))

# Pregunta 8: presupuesto como número
print("\n== Pregunta 8 ==")
con_simbolos = inquilinos["presupuesto_renta"].str.contains(r"[$,]", na=False)
print(f"Valores escritos con $ o comas: {con_simbolos.sum()}")

faltantes_antes = inquilinos["presupuesto_renta"].isna().sum()

inquilinos["presupuesto_renta"] = pd.to_numeric(
    inquilinos["presupuesto_renta"].str.replace(r"[$,]", "", regex=True)
)

print(f"Tipo de dato: {inquilinos['presupuesto_renta'].dtype}")
print(f"Faltantes antes: {faltantes_antes} | después: {inquilinos['presupuesto_renta'].isna().sum()}")
print(inquilinos["presupuesto_renta"].describe().round(2))

# Pregunta 9: valores atípicos e imposibles
print("\n== Pregunta 9 ==")
RANGOS_VALIDOS = {"edad": (18, 70), "horas_sueno": (3, 12)}

imposibles = {}
for columna, (minimo, maximo) in RANGOS_VALIDOS.items():
    valores = inquilinos[columna]
    imposibles[columna] = valores.notna() & ~valores.between(minimo, maximo)  # los límites sí son válidos
    print(f"{columna}: {imposibles[columna].sum()} imposibles -> {sorted(valores[imposibles[columna]].unique().tolist())}")

renta = inquilinos["presupuesto_renta"]

# 1. Cuartiles
q1 = renta.quantile(0.25)
q3 = renta.quantile(0.75)

# 2. Rango intercuartílico
iqr = q3 - q1

# 3. Límites
inf_15 = q1 - 1.5 * iqr
sup_15 = q3 + 1.5 * iqr
inf_3 = q1 - 3 * iqr
sup_3 = q3 + 3 * iqr

# 4. Contar los que quedan fuera
fuera_15 = (renta < inf_15) | (renta > sup_15)
fuera_3 = (renta < inf_3) | (renta > sup_3)

print("Q1:", q1, " Q3:", q3, " IQR:", iqr)
print("Fuera de 1.5 × IQR:", fuera_15.sum())
print("Fuera de 3 × IQR:", fuera_3.sum())

antes = inquilinos.isna().sum().sum()

for columna, marca in imposibles.items():
    inquilinos[columna] = inquilinos[columna].mask(marca)  # mask() pone NaN donde la marca es True
inquilinos["presupuesto_renta"] = renta.mask(fuera_3)

print(f"Faltantes antes: {antes:,} | después: {inquilinos.isna().sum().sum():,}")

# Pregunta 10: duplicados e imputación
print("\n== Pregunta 10 ==")
filas_antes = len(inquilinos)

inquilinos = inquilinos.drop_duplicates()                               # copias exactas
filas_sin_copias = len(inquilinos)
inquilinos = inquilinos.drop_duplicates(subset="id_inquilino", keep="first")  # identificadores repetidos
inquilinos = inquilinos.reset_index(drop=True)

print(f"Filas iniciales:                 {filas_antes:,}")
print(f"Copias exactas eliminadas:       {filas_antes - filas_sin_copias}")
print(f"Identificadores repetidos:       {filas_sin_copias - len(inquilinos)}")
print(f"Filas finales:                   {len(inquilinos):,}")

NUMERICAS = ["edad", "presupuesto_renta", "horas_sueno"]  # id_inquilino no se imputa
CATEGORICAS = inquilinos.select_dtypes(exclude="number").columns

relleno = {columna: inquilinos[columna].median() for columna in NUMERICAS}
relleno.update({columna: inquilinos[columna].mode()[0] for columna in CATEGORICAS})

# Tabla: qué valor se usa y cuántas celdas se rellenan en cada columna con faltantes
faltan = inquilinos.isna().sum()
tabla_relleno = pd.DataFrame(
    [(columna, faltan[columna], relleno[columna]) for columna in faltan[faltan > 0].index],
    columns=["columna", "celdas rellenadas", "valor usado"],
)

inquilinos = inquilinos.fillna(relleno)
print(tabla_relleno)

print(f"Filas: {len(inquilinos):,}")
print(f"Faltantes: {inquilinos.isna().sum().sum()}")
print(f"Identificadores repetidos: {inquilinos['id_inquilino'].duplicated().sum()}")

# ---------------------------------------------------------------- [C] Análisis univariado
# Pregunta 11: hábitos en porcentaje
print("\n== Pregunta 11 ==")
habitos = {
    "Fuma": inquilinos["fumador"] == "si",
    "Tiene mascotas": inquilinos["mascotas"] == "con mascotas",
    "Plan perfecto: quedarse en casa": inquilinos["plan_perfecto"] == "casa",
}

tabla_habitos = pd.DataFrame({
    "personas": {nombre: marca.sum() for nombre, marca in habitos.items()},
    "porcentaje": {nombre: round(marca.mean() * 100, 2) for nombre, marca in habitos.items()},
})
print(tabla_habitos)

# Pregunta 12: música
print("\n== Pregunta 12 ==")
musica = pd.DataFrame({
    "personas": inquilinos["musica_tipo"].value_counts(),
    "porcentaje": (inquilinos["musica_tipo"].value_counts(normalize=True) * 100).round(2),
})
print(musica)

plt.figure(figsize=(8, 5))
ax = sns.barplot(x=musica.index, y=musica["personas"], color="steelblue")
ax.bar_label(ax.containers[0], labels=[f"{p:.1f} %" for p in musica["porcentaje"]])
plt.title("Tipo de música preferido")
plt.xlabel("Tipo de música")
plt.ylabel("Número de inquilinos")
guardar("p12_musica.png")

# Pregunta 13: nivel educativo
print("\n== Pregunta 13 ==")
NIVELES = ["primaria", "secundaria", "universitaria", "maestria"]

educacion = pd.DataFrame({
    "personas": inquilinos["nivel_educativo"].value_counts(),
    "porcentaje": (inquilinos["nivel_educativo"].value_counts(normalize=True) * 100).round(2),
}).reindex(NIVELES)
print(educacion)

plt.figure(figsize=(8, 5))
porciones, _ = plt.pie(educacion["personas"], startangle=90, counterclock=False,
                       colors=sns.color_palette("Set2"), wedgeprops={"edgecolor": "white"})
etiquetas = [f"{nivel}: {p:.1f} %" for nivel, p in zip(educacion.index, educacion["porcentaje"])]
plt.legend(porciones, etiquetas, title="Nivel educativo", loc="center left", bbox_to_anchor=(1, 0.5))
plt.title("Distribución del nivel educativo")
plt.tight_layout()
guardar("p13_nivel_educativo.png")

# Pregunta 14: estadísticos de las numéricas
print("\n== Pregunta 14 ==")
print(inquilinos[NUMERICAS].describe().round(2))

TITULOS = {"edad": "Edad (años)", "presupuesto_renta": "Presupuesto de renta", "horas_sueno": "Horas de sueño"}
ANCHOS = {"edad": 2, "presupuesto_renta": 500, "horas_sueno": 0.5}  # ancho de cada barra

fig, ejes = plt.subplots(1, 3, figsize=(16, 4))
for eje, columna in zip(ejes, NUMERICAS):
    sns.histplot(inquilinos[columna], binwidth=ANCHOS[columna], color="steelblue", ax=eje)
    eje.set_title(f"Distribución: {TITULOS[columna]}")
    eje.set_xlabel(TITULOS[columna])
    eje.set_ylabel("Número de inquilinos")
plt.tight_layout()
guardar("p14_histogramas.png")

# Pregunta 15: grupos de edad
print("\n== Pregunta 15 ==")
grupo_edad = pd.cut(
    inquilinos["edad"],
    bins=[17, 25, 35, 50, 70],
    labels=["18-25", "26-35", "36-50", "51-70"],
)

grupos = pd.DataFrame({
    "personas": grupo_edad.value_counts(sort=False),
    "porcentaje": (grupo_edad.value_counts(sort=False, normalize=True) * 100).round(2),
})
print(grupos)

plt.figure(figsize=(8, 5))
ax = sns.barplot(x=grupos.index.astype(str), y=grupos["personas"], color="steelblue")
ax.bar_label(ax.containers[0], labels=[f"{p:.1f} %" for p in grupos["porcentaje"]])
plt.title("Inquilinos por grupo de edad")
plt.xlabel("Grupo de edad (años)")
plt.ylabel("Número de inquilinos")
guardar("p15_grupos_edad.png")

# ---------------------------------------------------------------- [D] Análisis bivariado
# Pregunta 16: ritmo y tabaco
print("\n== Pregunta 16 ==")
tabla_tabaco = pd.crosstab(inquilinos["ritmo"], inquilinos["fumador"], normalize="index") * 100
print(tabla_tabaco.round(2))

# Pregunta 17: presupuesto y escolaridad
print("\n== Pregunta 17 ==")
print(inquilinos.groupby("nivel_educativo")["presupuesto_renta"].agg(["count", "mean", "median"]).reindex(NIVELES).round(2))

plt.figure(figsize=(8, 5))
sns.boxplot(x="nivel_educativo", y="presupuesto_renta", data=inquilinos, order=NIVELES, color="steelblue")
plt.title("Presupuesto de renta por nivel educativo")
plt.xlabel("Nivel educativo")
plt.ylabel("Presupuesto de renta")
guardar("p17_presupuesto_educacion.png")

# Pregunta 18: sueño y ritmo
print("\n== Pregunta 18 ==")
print(inquilinos.groupby("ritmo")["horas_sueno"].mean().round(2).to_frame("promedio de horas"))

plt.figure(figsize=(8, 5))
sns.violinplot(x="ritmo", y="horas_sueno", data=inquilinos, color="steelblue")
plt.title("Horas de sueño según el ritmo")
plt.xlabel("Ritmo")
plt.ylabel("Horas de sueño")
guardar("p18_sueno_ritmo.png")

# Pregunta 19: probabilidad condicional
print("\n== Pregunta 19 ==")
tabla_musica = pd.crosstab(inquilinos["instrumento"], inquilinos["musica_alta"], normalize="index") * 100
print(tabla_musica.round(2))

# ---------------------------------------------------------------- [E] Asociación y correlación
# Pregunta 20: correlación
print("\n== Pregunta 20 ==")
correlacion = inquilinos[["edad", "presupuesto_renta", "horas_sueno"]].corr()
print(correlacion.round(3))

plt.figure(figsize=(7, 5))
sns.heatmap(correlacion, annot=True, fmt=".3f", cmap="coolwarm", vmin=-1, vmax=1)
plt.title("Mapa de calor de correlaciones")
plt.xlabel("Variable")
plt.ylabel("Variable")
plt.tight_layout()
guardar("p20_correlacion.png")

# Pregunta 21: ¿quién sale más de casa, los nocturnos o los madrugadores?
print("\n== Pregunta 21 ==")
salidas = pd.DataFrame({
    "Prefiere salir": inquilinos["plan_perfecto"] == "salir",
    "Va al cine": inquilinos["cine"] == "si",
})
porcentajes = (salidas.groupby(inquilinos["ritmo"]).mean() * 100).round(2)
print(porcentajes)

fig, ejes = plt.subplots(1, 2, figsize=(10, 4))
for eje, columna in zip(ejes, porcentajes.columns):
    sns.barplot(x=porcentajes.index, y=porcentajes[columna], color="steelblue", ax=eje)
    eje.bar_label(eje.containers[0], fmt="%.1f %%")
    eje.set_title(columna)
    eje.set_xlabel("Ritmo")
    eje.set_ylabel("Porcentaje de inquilinos")
plt.tight_layout()
guardar("p21.png")