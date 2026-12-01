# Guía de Conda y Docker para análisis reproducibles

## Preparación antes de la clase
Descomprime el taller. Abre la terminal en la carpeta que contiene environment.yml y Dockerfile. Comprueba con conda --version y docker version. En Windows usa una terminal donde Conda esté disponible y PowerShell para los comandos Docker. En macOS y Linux usa Bash o zsh. Docker Desktop debe estar iniciado y en modo contenedores Linux. Descarga los paquetes y construye la imagen antes de clase: conda env create -f environment.yml y docker build -t bio-repro:clase . requieren acceso a los registros de paquetes e imágenes si no están en caché. Una vez listos, las ejecuciones básicas no necesitan internet. Si ya existe el entorno o la imagen, verifica las versiones y omite el paso de creación correspondiente.

## Actividades
1. Crea el entorno Conda y ejecuta el análisis con umbral 500. Revisa el TSV. Exporta el YAML y reconstruye una copia. Ejecuta con conda run -n bio-repro-copia para comprobar la copia.
2. Ejecuta la imagen Docker con los mismos datos de entrada. Usa la variante de comando de tu sistema. Comprueba que docker.tsv exista en la carpeta del equipo anfitrión.
3. Compara las salidas. Repite ambos análisis con 700 bp usando --min-bp 700 y nombres conda_700.tsv y docker_700.tsv. Comprueba también que el comparador detecta diferencias si contrastas una salida de 500 con una de 700 (código 1).
4. Documenta los comandos, la serie y versión instalada de Python, ID de imagen, el umbral y los resultados en tu README. Si no puedes ejecutar una parte, registra el error y la verificación pendiente.


## Prerrequisitos

Conda operativo, Docker Engine o Docker Desktop iniciado y editor.  
Windows: terminal con Conda y PowerShell para Docker.  
Linux y macOS: terminal Bash o zsh.  
Descomprime el taller. Prepara el entorno y la imagen antes de clase.

```bash
conda --version
docker version
```

docker version debe mostrar Client y Server.

## Plan de trabajo · 120 minutos

00–15: comprobación y conceptos.  
15–45: crear, ejecutar y exportar un entorno Conda.  
45–55: pausa.  
55–85: ejecutar el análisis en Docker.  
85–110: comparar salidas y documentar.  
110–120: revisión y entrega.

## Qué reproduce cada herramienta

Conda resuelve paquetes para la plataforma donde instalas.  
Un Dockerfile describe cómo construir una imagen.  
Un contenedor es una ejecución de esa imagen.  
El repositorio Git conserva el código, las recetas y el README.

## Una entrada y dos ejecuciones

Usaremos los mismos TSV y FASTA sintéticos del taller de Git.  
El script conserva los sufijos de muestra y compara IDs exactos.  
Con umbral 500 bp: 4 IDs seleccionados, 3 comunes y 1 faltante.

## Receta Conda: environment.yml

El YAML declara el nombre, el canal y la dependencia directa.

```yaml
name: bio-repro
channels:
  - conda-forge
  - nodefaults
dependencies:
  - python=3.12
```

La versión 3.12 fija la serie. El parche puede variar.

## Creación y ejecución con Conda

Desde la raíz del taller. Si ya creaste el entorno, comienza en conda run.

```bash
conda env create -f environment.yml
conda run -n bio-repro python --version
conda run -n bio-repro python scripts/resumen.py --salida resultados/conda.tsv
```

Actividad: comprueba que el TSV de salida exista.

## Exportación y reconstrucción

Exporta solo lo solicitado explícitamente y revisa el archivo generado.  
Retira prefix si aparece. Cambia el nombre al reconstruir.

```bash
conda env export -n bio-repro --from-history > environment.exportado.yml
conda env create -n bio-repro-copia -f environment.exportado.yml
```

Si el export conserva un prefix local, elimina esa línea antes de compartirlo.

## Portabilidad y versiones

Un YAML de historial facilita reconstruir en otra plataforma.  
No bloquea todas las versiones transitivas ni sus builds.  
Para repetir una resolución exacta, conserva un lock por plataforma.  
Registra la versión de Python que realmente se utilizó.

## Pausa · 10 minutos

Al volver, ejecutaremos el mismo análisis en una imagen Docker.

## Imagen y contenedor

Desde la raíz del taller. Si ya construiste la imagen, omite el build.

```bash
docker build -t bio-repro:clase .
docker image ls bio-repro
docker run --rm bio-repro:clase --help
```

--rm elimina el contenedor al terminar. La imagen sigue disponible.

## Receta Docker: Dockerfile

La imagen base y el script forman la receta.  
Los datos y resultados se montarán durante la ejecución.

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY scripts/resumen.py /app/resumen.py
ENTRYPOINT ["python", "/app/resumen.py"]
```

Una etiqueta puede cambiar. Registra el ID de imagen; usa un digest si necesitas fijar la base.

## Docker · Linux y macOS

Monta las entradas en solo lectura y la carpeta de resultados con escritura.

```bash
mkdir -p resultados
docker run --rm --mount "type=bind,src=$PWD/datos,dst=/datos,readonly" \
  --mount "type=bind,src=$PWD/resultados,dst=/resultados" bio-repro:clase \
  --tabla /datos/muestras.tsv --fasta /datos/secuencias.fasta \
  --salida /resultados/docker.tsv
```

En Linux, si necesitas que el archivo sea de tu usuario, añade --user "$(id -u):$(id -g)".

## Docker · Windows PowerShell

Usa PowerShell con Docker Desktop en modo contenedores Linux.

```powershell
New-Item -ItemType Directory -Force resultados
docker run --rm --mount "type=bind,src=$($PWD.Path)/datos,dst=/datos,readonly" `
  --mount "type=bind,src=$($PWD.Path)/resultados,dst=/resultados" bio-repro:clase `
  --tabla /datos/muestras.tsv --fasta /datos/secuencias.fasta `
  --salida /resultados/docker.tsv
```

La comilla invertida al final de línea no debe llevar espacios después.

## Comparación de salidas

Revisa el contenido, no solo el mensaje de ejecución. El comparador normaliza LF y CRLF.

```bash
conda run -n bio-repro python scripts/comparar.py resultados/conda.tsv resultados/docker.tsv
```

Repite con --min-bp 700 en ambas ejecuciones y guarda las salidas con nombres distintos.

## Evidencia de reproducibilidad

Registra versiones, umbral, salidas y el identificador de la imagen.

```bash
conda run -n bio-repro python --version
docker run --rm --entrypoint python bio-repro:clase --version
docker image inspect --format '{{.Id}}' bio-repro:clase
```

El ID documenta qué imagen se usó; no garantiza que otra arquitectura use el mismo ID.

## Entrega y comprobación

Entrega el YAML exportado, evidencia de ejecución Docker y ambos TSV.  
Incluye el Dockerfile y un README breve con comandos, versiones y comparación.  
Si algo falla, anota el error y separa lo reproducido de lo pendiente.

## Diagnóstico y buenas prácticas

- **Conda no disponible:** abre una terminal inicializada para Conda. No necesitas activar el entorno si utilizas conda run.
- **Ping al motor:** si docker version no muestra Server, inicia Docker Desktop o verifica el contexto y tus permisos. No cambies permisos del socket.
- **Ruta no encontrada:** sitúate en la raíz del taller y crea resultados antes de montar. Evita Git Bash para este comando de Docker en Windows por la conversión de rutas.
- **Versiones diferentes:** Python puede tener distinto parche entre entornos. Compara las salidas y registra ambas versiones. Un tag no es un pin exacto; un YAML exportado desde historial tampoco.
- **README:** incluye propósito, requisitos, reconstrucción Conda, build y run Docker, datos de entrada, salidas y cómo repetir la comparación. No publiques datos sensibles ni archivos innecesarios.

## Fuentes oficiales
- https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html
- https://docs.conda.io/projects/conda/en/stable/commands/env/export.html
- https://docs.docker.com/engine/storage/bind-mounts/
- https://docs.docker.com/reference/dockerfile/
