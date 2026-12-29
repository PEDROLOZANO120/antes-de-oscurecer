# Antes de oscurecer

Tablero para que el COE decida, a las 4 de la tarde, quién duerme hoy en otro lado por peligro de deslizamientos y aluviones. Cubre los 7 cantones de Esmeraldas y los 22 de Manabí, en Ecuador.

**[Abrir el tablero](https://pedrolozano120.github.io/antes-de-oscurecer/)** · **[Abrir el visor](https://pedrolozano120.github.io/antes-de-oscurecer/visor/)** · [Documento técnico en PDF](documento_tecnico.pdf) · [en Word](documento_tecnico.docx) · [28 mapas de Esmeraldas para imprimir](mapas_esmeraldas.pdf)

> **No es una alerta oficial.** Apoya la decisión del COE. No reemplaza al INAMHI, a la Secretaría de Riesgos ni al ECU 911.

![Vista del tablero](vista.png)

## Qué hace

- Mide la lluvia que ya cayó en 72 horas y la que se espera en la noche, por zonas de unos 11 km.
- Dice si toca salir antes de oscurecer, preparar la salida o vigilar.
- Muestra en el mapa qué manzanas están bajo una ladera o junto a una quebrada, y cuenta cuánta gente vive ahí.
- Lleva los límites oficiales de provincia, cantón y parroquia, y dice en qué parroquia está cada manzana y cada sector.
- Ordena las quebradas que conviene limpiar primero.
- Llena ocho papeles listos para imprimir: hoja para la plenaria, resolución, mensajes, hojas de brigada y otros.
- Dibuja mapas A3 de la provincia, de cada cantón y de cada poblado, con escala, norte, coordenadas y leyenda.
- Si el satélite falla, llena esas horas con el modelo europeo y lo dice.

Se abre en computadora o teléfono, sin instalar nada. Después de abrirlo una vez, vuelve a abrir sin internet. También funciona como archivo. Sin internet la lluvia se escribe a mano.

## El visor que lo acompaña

El [visor de Manabí y Esmeraldas](https://pedrolozano120.github.io/antes-de-oscurecer/visor/) ayuda a escoger los sectores que se inundan por el río, que el tablero no decide con la lluvia del cantón. Muestra, para cada uno de los 29 cantones:

- A quién llega el agua si sube 1, 2, 3 o 5 metros sobre el río.
- El agua que vio el radar en 2026 y, en 15 cantones, cómo se compara con 2015 a 2025.
- La lluvia de las próximas 48 horas y la probabilidad de 20, 30, 50 y 80 mm.
- La zona inundable oficial, las orillas que se come el río y el peligro de deslizamiento.
- Quién vive en cada manzana y cada poblado, y qué pesa en una evacuación.
- Los lugares que reportó la Secretaría de Riesgos, una tabla por parroquia y los datos para descargar.

Las manzanas que se eligen en su mapa pasan al tablero con un botón. Hay [una copia de un solo archivo](https://pedrolozano120.github.io/antes-de-oscurecer/visor/visor_manabi_esmeraldas.html) para trabajar sin internet.

[![Vista del visor](visor/vista.png)](https://pedrolozano120.github.io/antes-de-oscurecer/visor/)

Lo que no puede hacer:

- No es un modelo hidráulico ni avisa crecidas.
- El radar alcanza a ver el 24 % de la zona inundable oficial de Manabí y el 3 % de la de Esmeraldas. Lo demás baja en horas o queda bajo árboles y casas.
- El mapa oficial de inundaciones no evaluó las ciudades, donde vive el 55 % de la gente. Ahí solo queda la altura sobre el río, que puede fallar 2 o 3 m.
- De 86 lugares inundados que reportó la Secretaría de Riesgos, 27 no tienen señal en ningún mapa del visor.
- De los tres barrios de Esmeraldas que el COE mandó evacuar por inundación, señala dos: la isla Luis Vargas Torres y La Propicia. La Tolita 1 se le escapa.
- En Esmeraldas no hay pluviómetros publicados y la lluvia de 48 horas no se pudo comprobar.

## Cómo decide

Esta es la regla del tablero, para deslizamientos y aluviones.

| Resultado | Cuándo |
|---|---|
| **Salir antes de oscurecer** | 72 horas con 30 mm o más y noche con 15 mm o más; o 72 horas con 150 mm o más; o pedido oficial de evacuar |
| **Preparar la salida** | Noche con 15 mm o más; o 72 horas con 30 mm o más y noche con 8 mm o más; o 72 horas con 100 mm o más; o advertencia del INAMHI |
| **Vigilar** | Todo lo demás. No significa «seguro» |

Se decide a las 16:00. Un «Salir» vale hasta las 08:00 aunque los datos bajen durante la noche.

## Qué tan bien funciona

Se probó con 700 noches reales, de noviembre y diciembre de 2026, en 14 lugares.

- Habría dicho «Salir» en 8 de las 9 noches con muertos, donde ocurrieron 55 de las 56 muertes.
- Al escoger los límites sin mirar un temporal y probarlos en él, acierta en 7 de 9 noches y 50 de 56 muertes. Es la cifra más prudente.
- «Salir» apareció en 179 de las 700 noches. En 68 de ellas llovió menos de 5 mm.
- Sin ninguna imagen del satélite, solo con el modelo europeo, acierta en las mismas 8 de 9 noches.

## Límites

- El INAMHI todavía no ha revisado los límites de lluvia.
- No avisa las crecidas de la tarde, ni la crecida de ríos grandes, ni el oleaje.
- No dice qué casa se va a caer. Un técnico debe revisar cada sector.
- El mapa señala bien las laderas, se queda corto en quebradas y no muestra la inundación de los ríos: para eso está el visor.
- Las personas son las del Censo 2022.
- Las advertencias del INAMHI se marcan a mano: el tablero no las recibe solo.
- Los límites de cantón y parroquia son referenciales. En dos sitios de San Lorenzo el INEC usa otra línea desde 2026.

El documento técnico explica los datos, el método, las pruebas y lo que falta.

## Qué hay aquí

| Archivo | Contenido |
|---|---|
| `index.html` | El tablero completo, en un solo archivo |
| `documento_tecnico.pdf`, `.docx` | Cómo se usa, cómo se elaboró y cómo se probó |
| `visor/` | El visor: la página, un archivo de datos por cantón, la copia de un solo archivo y la licencia de los datos |
| `mapas_esmeraldas.pdf` | 28 mapas A3: la provincia, sus 7 cantones y 20 de sus poblados |
| `noches_probadas.csv` | Las 700 noches de prueba |
| `SECURITY.md`, `HUELLAS.txt` | Cómo está protegido, cómo saber si una copia es la original y cómo publicarlo en otro sitio |
| `sw.js`, `manifest.webmanifest`, `icono-*.png`, `version.json` | Para que abra sin internet, se instale en el teléfono y avise de versiones nuevas |
| `codigo/` | Programa de la página, datos preparados, preparación y pruebas. Empiece por `codigo/LEEME.txt` |

## Datos

Lluvia: IMERG de la NASA, por GIBS. Pronóstico: Open-Meteo (CC BY 4.0). Relieve: Copernicus GLO-30, © DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018, provisto por COPERNICUS de la Unión Europea y la ESA. Personas y manzanas: INEC. Límites: CONALI (cantones, noviembre de 2024; parroquias rurales, 2022) y CNE (parroquias urbanas, 2022); el de Sosote, del INEC. Nombres de lugares y costa de Colombia: © colaboradores de OpenStreetMap (ODbL). El visor usa además el radar Sentinel-1, el mapa de susceptibilidad a inundaciones del Ministerio de Agricultura y Ganadería, FABDEM, Global Surface Water y los informes de la Secretaría de Riesgos: vea [visor/LICENCIA_DATOS.txt](visor/LICENCIA_DATOS.txt). Cada dato conserva las condiciones de su fuente.

## Autoría y uso

Elaborado por Claude, inteligencia artificial de Anthropic, con la asesoría de Pedro Harrys Lozano Mendoza, docente de la Universidad Técnica Estatal de Quevedo (UTEQ), que trabaja en riesgos por lluvias, deslizamientos e inundaciones.

La Prefectura de Esmeraldas, los COE, los municipios y cualquier institución pueden usarlo, copiarlo y adaptarlo sin costo, citando la autoría. Quien lo cambie debe decirlo y ponerle otra fecha. Se entrega sin garantía. El código tiene [licencia MIT](LICENSE). Dos capas del visor, la zona inundable y la altura sobre el río, se comparten con la licencia de sus fuentes, CC BY-NC-SA 4.0: citar, sin uso comercial y compartir igual.
