# Sistema de Gestión de Incidencias
Aplicación académica en Python, Streamlit y Supabase con 7 tablas:
areas, usuarios, categorias, prioridades, estados, incidencias y seguimientos.

## Supabase
Abre SQL Editor > New query, pega todo `database/schema.sql` y ejecuta.

## Local
Crea `.streamlit/secrets.toml` a partir de `.streamlit/secrets.toml.example` y coloca el Project URL y la clave publishable del mismo proyecto.
En PowerShell, dentro de la carpeta del proyecto:
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```
Si el comando `py` no funciona, utiliza la ruta completa de tu Python:
```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m pip install -r requirements.txt
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m streamlit run app.py
```

## GitHub y Streamlit Cloud
Sube app.py, servicios.py, modelos.py, requirements.txt, database/schema.sql, README.md y .gitignore.
No subas `.streamlit/secrets.toml`. En Streamlit Cloud > App settings > Secrets agrega:
```toml
SUPABASE_URL = "https://TU-PROYECTO.supabase.co"
SUPABASE_KEY = "TU_CLAVE_PUBLISHABLE"
```
Guarda y reinicia.

## Seguridad
Las políticas RLS de este SQL permiten acceso abierto con la clave publishable para facilitar una demostración académica. Cualquier visitante podría leer o modificar los datos. Usa datos ficticios y no almacenes datos personales reales hasta implementar autenticación y políticas RLS por usuario. Nunca publiques la clave service_role.
