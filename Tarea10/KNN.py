import os
import urllib.request
import matplotlib
matplotlib.use("Agg")  # Necesario en Codespaces para guardar graficas sin pantalla
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

carpeta_actual = os.path.dirname(os.path.abspath(__file__))
ruta_csv = os.path.join(carpeta_actual, "diamonds.csv")
url_dataset = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/diamonds.csv"

# 1. Descargar el dataset real desde internet (53,940 registros)
if not os.path.exists(ruta_csv):
    print("Descargando dataset 'diamonds.csv' desde GitHub...")
    with urllib.request.urlopen(url_dataset, timeout=20) as respuesta:
        with open(ruta_csv, "wb") as archivo:
            archivo.write(respuesta.read())
    print("Descarga completada.\n")

# Cargar el dataset descargado
df = pd.read_csv(ruta_csv).dropna()

# Variables numericas de entrada (X) y categoria a predecir (y)
columnas_x = ["carat", "depth", "table", "price", "x", "y", "z"]
X = df[columnas_x].values
y = df["cut"].values

print(f"Dataset: Diamonds (seaborn-data / GitHub)")
print(f"Total de registros: {X.shape[0]}")
print(f"Caracteristicas usadas: {columnas_x}")
print(f"Clases a predecir: {np.unique(y)}\n")

# 2. Dividir en entrenamiento (80%) y prueba (20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# 3. Escalar los datos para que todas las variables tengan el mismo peso
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 4. Probar distintos valores impares de K
valores_k = [3, 5, 7, 9, 11]
precisiones = []

for k in valores_k:
    modelo = KNeighborsClassifier(n_neighbors=k, metric="euclidean", n_jobs=-1)
    modelo.fit(X_train_scaled, y_train)
    predicciones = modelo.predict(X_test_scaled)
    acc = accuracy_score(y_test, predicciones)
    precisiones.append(acc)
    print(f"K = {k:2d} -> Precision (Accuracy): {acc:.4f}")

mejor_idx = int(np.argmax(precisiones))
mejor_k = valores_k[mejor_idx]
print(f"\nMejor valor encontrado: K = {mejor_k} con precision de {precisiones[mejor_idx]:.4f}\n")

# 5. Entrenar modelo final con el mejor K y mostrar metricas
knn_final = KNeighborsClassifier(n_neighbors=mejor_k, metric="euclidean", n_jobs=-1)
knn_final.fit(X_train_scaled, y_train)
y_pred = knn_final.predict(X_test_scaled)

print("Reporte de clasificacion:")
print(classification_report(y_test, y_pred))

# 6. Guardar la grafica de resultados en Tarea10/
fig, ejes = plt.subplots(1, 2, figsize=(14, 5))

ejes[0].plot(valores_k, precisiones, marker="o", linestyle="-", color="teal")
ejes[0].set_title("Precision en prueba segun el valor de K")
ejes[0].set_xlabel("Numero de vecinos (K)")
ejes[0].set_ylabel("Accuracy")
ejes[0].set_xticks(valores_k)
ejes[0].grid(True, linestyle="--", alpha=0.6)

ConfusionMatrixDisplay.from_predictions(
    y_test, y_pred, ax=ejes[1], cmap="Blues", colorbar=False, xticks_rotation=30
)
ejes[1].set_title(f"Matriz de Confusion (K = {mejor_k})")

plt.tight_layout()
ruta_grafica = os.path.join(carpeta_actual, "grafica_knn.png")
plt.savefig(ruta_grafica, dpi=150)
print(f"Grafica guardada en: {ruta_grafica}")