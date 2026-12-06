# Tasa de cambio RD$ → USD y EUR (Flask + templates) en Azure App Service, Python 3.15

Rutas: `/` (página con conversor), `/api/tasas` (JSON), `/health`.
Las tasas vienen de open.er-api.com (sin clave) y se guardan en caché 10 minutos.

## Probar en local
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # http://localhost:8000
```

## Desplegar con Azure CLI
Ejecuta desde la carpeta del proyecto. Cambia `NOMBRE-UNICO` por un nombre global único.

```bash
az login

az group create --name rg-appservice-demo --location eastus2

az appservice plan create \
  --name plan-demo --resource-group rg-appservice-demo \
  --sku B1 --is-linux

az webapp create \
  --name NOMBRE-UNICO --resource-group rg-appservice-demo \
  --plan plan-demo --runtime "PYTHON:3.15"

# Comando de inicio
az webapp config set \
  --name NOMBRE-UNICO --resource-group rg-appservice-demo \
  --startup-file "gunicorn --bind=0.0.0.0 --timeout 600 app:app"

# Subir el código (compila con Oryx e instala requirements.txt)
az webapp up --name NOMBRE-UNICO --resource-group rg-appservice-demo
```

Abre `https://NOMBRE-UNICO.azurewebsites.net`

## Qué practicar
- **Logs:** `az webapp log tail --name NOMBRE-UNICO --resource-group rg-appservice-demo`
- **Escalar:** `az appservice plan update --name plan-demo --resource-group rg-appservice-demo --sku S1`
- **Deployment slots** (requieren SKU Standard o superior): crea un slot `staging` y haz swap.
- **Health check:** configura `/health` en Monitoring > Health check.
- **App Settings:** saca `API_URL` y `CACHE_SEGUNDOS` de `app.py` a variables de entorno (Configuration > Environment variables).

## Limpieza (evita costos)
```bash
az group delete --name rg-appservice-demo --yes --no-wait
```
