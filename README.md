# UMBRAL · Personajes

21 modelos GLB de Meshy con imágenes integradas. Hay 14 humanos y 7 robots. Los primeros 19 se numeraron por orden de exportación.

### [Sonda Austral · Lore, ilustraciones y combate](lore/SONDA.md)

| Modelo | Dimensión | Triángulos | Origen |
|---|---|---:|---|
| [06 · El Celador](robots/06-Celador.glb) | 2,06 m de alto | 33.851 | Suelo |
| [07 · El Sereno](robots/07-Sereno.glb) | 90 cm de ancho | 29.546 | Centro |

Ambos se generaron con Meshy T3 y texturizado PBR solicitado a 8K. Son modelos estáticos para preparar el rig y las animaciones. Las referencias PNG están en [referencias](referencias/).

## Descarga para Claude o desarrollo local

Usá un entorno con Git LFS. El repositorio es público. Desde Git Bash o Linux ejecutá

```bash
git lfs install
git clone https://github.com/Jiarias1996/umbral-character-assets.git
cd umbral-character-assets
git lfs pull
git lfs fsck
sha256sum -c SHA256SUMS
```

Verificá los 21 resultados antes de importar en Blender o Godot. Si un GLB se abre como texto con una línea que empieza por `version https://git-lfs`, todavía falta descargar el objeto binario.

Conservá los originales en `humanos/` y `robots/`. Para cambios de materiales, rigging y animaciones, trabajá en copias dentro de `derivados/`. La importación inicial verificó geometría, imágenes y archivos distintos. No evaluó esqueletos ni movimientos.
