# EDA de 12,170 inquilinos: ¿cómo son los futuros compañeros de departamento?

Análisis exploratorio de datos de personas que buscan compañero de departamento (Práctica 2, Introducción a la Ciencia de Datos).

Datos: ds_inquilinos_ruido.csv (12,170 filas y 21 columnas, Práctica 2).

## Contenido

- `eda_inquilinos.py`: limpieza de los datos y respuestas a las 20 preguntas.
- `ds_inquilinos_ruido.csv`: datos originales.
- `figuras/`: gráficas que genera el análisis.

## Cómo ejecutarlo

```
python -m venv .venv
pip install pandas numpy matplotlib seaborn
python3 eda_inquilinos.py
```

## Pregunta 21: ¿quién sale más de casa, los nocturnos o los madrugadores?

Aquellos inquilinos con ritmo nocturno tienen actividades fuera de casa casi el doble que los madrugadores.

De los madrugadores, el 31.10% prefiere salir y al 36.38% le gusta ir al cine.

De los nocturnos, el 65.37% prefiere salir y el 63.79% va al cine.

![Salidas según el ritmo](figuras/p21.png)
