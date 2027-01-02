# UMBRAL · Personajes

19 modelos originales de Meshy en formato GLB con geometría e imágenes integradas. Las carpetas corresponden a las dos tandas de generación (14 humanos y 5 robots). La numeración sigue el orden de exportación, sin asignar nombres de personajes.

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

Verificá los 19 resultados antes de importar en Blender o Godot. Si un GLB se abre como texto con una línea que empieza por `version https://git-lfs`, todavía falta descargar el objeto binario.

Conservá los originales en `humanos/` y `robots/`. Para cambios de materiales, rigging y animaciones, trabajá en copias dentro de `derivados/`. La importación inicial verificó geometría, imágenes y archivos distintos. No evaluó esqueletos ni movimientos.

## Movimientos

La carpeta `humanos_movimiento_completo/` tiene los 14 humanos con el mismo repertorio: locomoción, terror, golpes, cara, pistola y escopeta, cada uno con su manera de moverse. Empezá por su `INFORME.md` y por `COMO_USARLO_EN_GODOT.md`. Los créditos de las capturas de movimiento, que hay que conservar, están en `LICENCIAS.md`. Las carpetas `*_h01/` son las etapas anteriores, hechas solo con el humano 01.
