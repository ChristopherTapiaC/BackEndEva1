# API REST – FastAPI + SQLite (Windows)

Esta aplicación te permite registrar y administrar productos, clientes y ventas de forma sencilla. Al vender, el sistema descuenta stock, guarda el precio usado en ese momento y recalcula el total automáticamente. También puedes ver resúmenes de cuáles son los productos más vendidos y los clientes que más compran. Todo queda guardado en un archivo de base de datos local llamado app.db que se genera automaticamente al iniciar la API.

---

## a) Requisitos e instalación (Windows)

- Tener **Python 3.10 o superior** (verifica con `py --version`).
- Abre **PowerShell** dentro de la carpeta raíz del proyecto y ejecuta:
```powershell
pip install -r requirements.txt
```

---

## b) Cómo ejecutar

Desde la carpeta del proyecto, ejecuta:
```powershell
uvicorn main:app --reload
```

Abre en el navegador:
- Página principal: **http://127.0.0.1:8000**
- Documentación interactiva: **http://127.0.0.1:8000/docs** (ahí puedes probar todo paso a paso)

---

## c) Descripción de la funcionalidad

- **Productos**: puedes agregar productos nuevos, ver la lista, editar precio/stock y desactivar un producto si ya no quieres venderlo (sin borrar su historial).
- **Clientes**: puedes registrar clientes con sus datos básicos y actualizarlos cuando lo necesites.
- **Ventas**: al crear una venta, eliges el cliente y los productos con sus cantidades. El sistema:
  - Revisa que haya stock suficiente;
  - Descuenta el stock usado;
  - Guarda el precio por cada producto tal como estaba en ese momento (para que el total no cambie si después modificas el precio);
  - Calcula el total de la venta.
- **Detalle de venta**: si te equivocaste o quieres ajustar una venta, puedes agregar más productos a esa venta, cambiar cantidades o eliminar un producto del detalle. El sistema repone o descuenta stock según corresponda y recalcula el total de la venta.
- **Reportes**: con un clic puedes ver los productos más vendidos (cantidad y dinero generado) y los clientes con más compras. Sirve para tomar decisiones rápidas (por ejemplo, qué reponer antes o qué promociones hacer).

## d) Archivo .db

- La primera vez que ejecutas la app, se crean las tablas y se cargan productos de ejemplo. Si quieres reiniciar todo, cierra el servidor, borra `app.db` y vuelve a ejecutar.
- Toda la interacción práctica (agregar, editar, borrar, consultar) la puedes hacer desde **/docs**, sin necesidad de herramientas externas.
