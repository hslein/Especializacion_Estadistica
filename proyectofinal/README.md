# El dólar: ¿cubrir hoy o esperar?

**Para:** gerencia financiera de la importadora (Manizales)
**Asunto:** pago en dólares que vence en tres meses
**Estado:** avance preliminar. La recomendación sobre la cobertura todavía no está lista.

## La pregunta
Cubrir hoy el pago o esperar tres meses.

## Lo que sabemos hasta ahora
- A tres meses, suponer que la tasa será la de hoy falla en promedio $235,91 por dólar en 2020–2022 (5,89 %) y $197,73 desde 2023 (5,08 %).
- Ese es el punto de comparación (línea base) que cualquier modelo debe superar.
- El riesgo de esperar es amplio: hasta 2022, en el 90 % central de los casos la tasa cambió entre −7,7 % y +14,6 % en 91 días.

## Qué falta
Cerrar la comparación de modelos, suponer un costo de cobertura y convertir el resultado en una regla de decisión.

## Cómo reproducir
```bash
pip install -r requirements.txt
python congelar_datos.py     # opcional: la copia ya está en datos/trm_congelada.csv
jupyter notebook p02_el_dolar.ipynb
```
El cuaderno también se puede abrir en Google Colab y correr con "Ejecutar todo".

**Datos:** TRM, Superintendencia Financiera de Colombia, [datos.gov.co, conjunto 32sa-8pi3](https://www.datos.gov.co/d/32sa-8pi3), CC BY-SA 4.0. La copia incluye las tasas con inicio de vigencia hasta el 12 de diciembre de 2026.
