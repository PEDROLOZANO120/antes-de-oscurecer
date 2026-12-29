# Seguridad y privacidad

## Cómo avisar de una falla

Abra un aviso en [Issues](https://github.com/PEDROLOZANO120/antes-de-oscurecer/issues): qué hizo, qué salió mal, en qué navegador y con qué versión (está al pie de la página). Los avisos son públicos: no ponga nombres, teléfonos ni datos de personas.

Si la falla puede hacer que el tablero dé una decisión equivocada, dígalo en el título. Mientras se corrige, decida con la lluvia medida a mano.

## Cómo está protegido

- **No hay servidor, cuentas ni contraseñas.** Lo que se escribe queda en el navegador de quien lo usa.
- **Conexiones cerradas.** La página solo puede hablar con la NASA (lluvia), Open-Meteo (pronóstico) y este sitio (para saber si hay una versión nueva). El visor, solo con Open-Meteo y este sitio. El navegador impide cualquier otra.
- **Programa sellado.** La cabecera lleva la huella SHA-256 del programa. Si alguien lo cambia sin volver a armar la página, o si un texto trae otro programa dentro, el navegador no lo ejecuta.
- **Todo lo que entra se revisa.** Lo guardado, las copias ajenas y las respuestas de los servicios pasan por el mismo filtro: solo queda lo que tiene la forma y los valores esperados.
- **Sin cookies ni estadísticas.** Los pedidos salen sin cookies y sin decir desde qué página vienen.

El sello protege contra textos y copias dañinas. No protege contra quien entregue una página distinta: para eso están las huellas.

## Cómo saber si una copia es la original

En Windows, abra PowerShell en la carpeta del archivo y escriba:

```powershell
Get-FileHash .\antes_de_oscurecer.html
```

El resultado tiene que ser igual al de [HUELLAS.txt](HUELLAS.txt). Lea esa lista en este sitio, no en la copia que le entregaron.

## Si su institución lo publica en su propio sitio

Es lo recomendable para el uso diario de un COE. Suba `index.html`, `sw.js`, `manifest.webmanifest`, `icono-192.png` e `icono-512.png` a una dirección con https que no comparta con otras aplicaciones, y pida que el servidor agregue estas cabeceras:

```
Content-Security-Policy: frame-ancestors 'self'
Strict-Transport-Security: max-age=31536000
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer
Permissions-Policy: camera=(), geolocation=(), microphone=()
```

`sw.js` guarda la página para que abra sin internet. No guarda la lluvia ni lo que escribe la persona.

Si también quiere el visor, suba la carpeta `visor` completa junto a `index.html`. Así los sectores que se eligen en él llegan a su propio tablero. Sin esa carpeta, los enlaces llevan al visor y al tablero de este sitio.

## Datos de personas

Las cantidades por manzana son las que publica el INEC. La hoja de brigada ya llena dice quién se quedó en su casa: es reservada y la institución que la usa responde por ella, según la Ley Orgánica de Protección de Datos Personales (Registro Oficial, Suplemento 459, 26 de mayo de 2021).
