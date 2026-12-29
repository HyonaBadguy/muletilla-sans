# Cómo ayudar

## Agregar una frase

1. Abre el archivo de [`frases/`](frases) que corresponda: `aperturas`, `enfasis`, `contrastes`, `grandilocuencia`, `cierres` o `chatbot`.
2. Escribe la frase en una línea, en minúsculas y con sus tildes.
3. Usa paréntesis para las variantes: `cabe (destacar/señalar) que` vale por dos frases.
4. Abre un pull request y pega uno o dos ejemplos reales donde la viste.

Cada frase debe tener entre 5 y 60 caracteres. No hace falta reconstruir la fuente: lo hacemos al aceptar el cambio.

## Qué frases entran

Las que se pueden borrar o cambiar por algo concreto sin perder información. Una expresión corriente que casi siempre se usa con sentido propio («¿quieres que te…?») se queda fuera, porque ensucia textos normales.

Si la frase es típica de un país, dilo en el pull request.

## Avisar de un falso positivo

Abre un issue con la oración completa. Si el arreglo es claro, agrega la oración a `pruebas/limpio.txt`.

## Cambiar el código

1. Haz un fork y una rama.
2. Sigue los pasos de «Mejorarla» del [README](README.md#mejorarla) para construir y probar.
3. Si cambias `frases/`, `construir.py` o `plantilla.html`, `probar.py` debe terminar con 0 fallos.
4. Abre un pull request y explica qué cambia para quien usa la fuente.
