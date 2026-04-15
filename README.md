# 🔍 Subdomain Enumerator — Herramienta de Enumeración y Reconocimiento de Red

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Licencia](https://img.shields.io/badge/Licencia-MIT-green)
![Estado](https://img.shields.io/badge/Estado-Funcional-brightgreen)
![Categoría](https://img.shields.io/badge/Categoría-Redes%20%7C%20Seguridad-orange)

Herramienta de línea de comandos desarrollada en Python para la **enumeración activa de subdominios** de un dominio objetivo. Realiza verificación HTTP/HTTPS en tiempo real, resolución DNS, extracción de títulos de respuesta y clasificación por código de estado. Diseñada para auditorías de red, reconocimiento de infraestructura y evaluaciones de seguridad.

---

## 🚀 Características

- **Enumeración multi-threaded** — hasta 15 hilos concurrentes para máxima velocidad
- **Soporte dual HTTP/HTTPS** — prueba ambos protocolos automáticamente
- **Resolución DNS cacheada** — minimiza lookups redundantes
- **Extracción de título HTML** — obtiene el `<title>` de cada subdominio respondiendo
- **Clasificación por código de estado** — colores por rango (2xx verde, 3xx cian, 4xx/5xx rojo)
- **Salida limpia y tabular** — fácil de leer y exportar
- **Manejo de señales (SIGINT)** — interrupción limpia con `Ctrl+C`
- **Sin dependencias externas** — usa únicamente la librería estándar de Python

---

## 📋 Requisitos

- Python **3.6+**
- Sin instalación de paquetes externos (solo stdlib)

---

## ⚙️ Uso

```bash
python3 enumeration_fixed.py <dominio>
```

### Ejemplo

```bash
python3 enumeration_fixed.py ejemplo.com
```

### Salida esperada

```
▌ Live subdomain probe (ejemplo.com) — búsqueda local + verificación HTTP

STATUS   │ URL                                                         │ TITLE                                         │ IP
──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
[200]    │ https://www.ejemplo.com                                     │ Bienvenido a Ejemplo                          │ 93.184.216.34
[301]    │ https://mail.ejemplo.com                                    │ -                                             │ 93.184.216.34
[403]    │ https://admin.ejemplo.com                                   │ Acceso denegado                               │ 93.184.216.34
──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

[✓] Total encontrados: 3
```

---

## 🧪 Subdominios que verifica

El script prueba más de **60 subdominios comunes**, incluyendo:

| Categoría         | Ejemplos                                         |
|-------------------|--------------------------------------------------|
| Infraestructura   | `www`, `mail`, `ftp`, `ns1`, `ns2`, `smtp`      |
| Administración    | `admin`, `cpanel`, `whm`, `panel`, `portal`     |
| Desarrollo        | `dev`, `test`, `staging`, `beta`, `sandbox`      |
| APIs              | `api`, `v1`, `v2`, `api-v1`, `api-test`         |
| CDN / Estáticos   | `cdn`, `static`, `assets`, `images`             |
| DevOps            | `jenkins`, `git`, `gitlab`, `monitoring`        |
| Aplicaciones      | `app`, `mobile`, `dashboard`, `shop`            |

---

## 🏗️ Arquitectura del Código

```
enumeration_fixed.py
├── resolve_ip()          → Resolución DNS con caché
├── TitleExtractor        → Parser HTML personalizado (sin beautifulsoup)
├── get_title()           → Extrae <title> de respuestas HTTP
├── probe_url()           → Verifica HTTP/HTTPS y retorna status + metadata
├── generate_subdominios()→ Genera lista de targets a probar
└── main()                → Orquestador con threading y output coloreado
```

---

## 🔐 Contexto de Uso

Esta herramienta fue desarrollada con fines de **aprendizaje, auditoría autorizada y reconocimiento en entornos de prueba**. Forma parte de mi formación como Técnico en Conectividad y Redes con especialización en herramientas de automatización y diagnóstico de infraestructura.

> ⚠️ **Importante**: Usar esta herramienta únicamente sobre dominios propios o con autorización expresa del propietario. El uso sin autorización puede ser ilegal.

---

## 👤 Autor

**Jairo Leiva**  
Ingeniero en Conectividad y Redes | Automatización de Infraestructura  
🎓 Especialización en herramientas de diagnóstico, reconocimiento de red y scripting  
📍 Chile  
[![GitHub](https://img.shields.io/badge/GitHub-FLOPPA42-181717?logo=github)](https://github.com/FLOPPA42)

---

## 📄 Licencia

MIT License — libre para usar, modificar y distribuir con atribución.
