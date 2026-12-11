# EcoRisk Perú
Aplicación académica de diagnóstico preliminar de botaderos. 30 criterios, seis dimensiones, matriz ordinal, fotografías, mapa, caso ficticio, CSV, JSON y PDF. No es una metodología oficial ni validada. No acredita contaminación ni riesgo sanitario real.

## Publicación
1. Descomprime el ZIP. Crea un repositorio GitHub y sube todos los archivos de esta carpeta (incluida .streamlit/config.toml).
2. En https://share.streamlit.io crea una aplicación desde el repositorio, rama main y archivo principal app.py.
3. Pulsa Deploy. No requiere secretos.

## Ejecución local
Python 3.11 recomendado. `pip install -r requirements.txt` y `streamlit run app.py`.

## Uso
Inicio → caso ficticio o expediente vacío → ficha → inspección (guardar cada criterio) → diagnóstico → informe. Exporta JSON antes de cerrar la sesión; no hay base de datos persistente. Las fotos se exportan en PDF, no JSON. No introduzcas datos personales innecesarios. Los mapas requieren conexión. La carga de un expediente reemplaza el anterior.

## Método
P y S de 1 a 5; R=P*S únicamente para escenarios observados. Prioridad máxima, no clasificación global oficial. Los criterios no verificables, no observados y no aplicables quedan sin puntuación. Justificar cada registro. Los umbrales son una propuesta académica y requieren validación. Consultar normativa vigente antes de uso institucional.
