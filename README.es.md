<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Echa una mano, o una GPU, a proyectos de código abierto que lo necesitan" width="100%">
</p>

# OpenSourceAid

**Echa una mano —o una GPU— a proyectos de código abierto que lo necesitan.**

OpenSourceAid es un centro de ayuda mutua voluntaria para el código abierto. Algunos proyectos llevan años parados con un error que nadie tiene tiempo de investigar, una suite de pruebas que nadie sabe ejecutar o una documentación que nadie ha escrito. Algunos estudiantes y mantenedores tienen un experimento claro entre manos pero no capacidad de cómputo de sobra. Del otro lado, hay desarrolladores con una hora libre, una habilidad o una máquina inactiva.

Este repositorio es donde ambas partes se encuentran — y donde cada contribución se registra, se verifica y se celebra.

[![Validar datos](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![Licencia: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PRs bienvenidos](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![Idiomas](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#idiomas)

**Lee en tu idioma:**
[English](README.md) ·
[简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) ·
[한국어](README.ko.md) ·
[Español](README.es.md) ·
[Deutsch](README.de.md) ·
[Français](README.fr.md) ·
[Português (BR)](README.pt-BR.md) ·
[Русский](README.ru.md)

---

## Elige tu camino

| Estoy aquí para… | Empieza aquí |
| --- | --- |
| **Conseguir ayuda** para un proyecto atascado | [Abrir una solicitud de proyecto](../../issues/new?template=project-help.yml) |
| **Echar una mano** — código, revisión, pruebas, documentación, traducción | [Explorar solicitudes abiertas](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **Registrar una contribución** que ya entregaste | [Enviar un registro de contribución](../../issues/new?template=contribution.yml) |
| **Apuntarte como voluntario** para que la gente pueda encontrarte | [Unirte a la lista de voluntarios](../../issues/new?template=join-volunteer.yml) |
| **Compartir un proyecto, una experiencia o buscar un compañero** | [Iniciar un hilo comunitario](../../issues/new?template=community.yml) |

No hace falta cuenta, tarjeta de crédito ni compromiso a largo plazo para ayudar. Diez minutos reproduciendo un error son una contribución de verdad.

---

## Cómo funciona

### Si tu proyecto está atascado

1. **Abre una solicitud** con el [formulario de ayuda para proyectos](../../issues/new?template=project-help.yml). Enlaza el repositorio público (o una reproducción mínima), describe exactamente dónde te has atascado, qué has intentado ya y cómo se ve un buen resultado.
2. **Habla con quienes ayudan** en el hilo del issue. Responde preguntas, comparte lo que tengas y mantén el alcance pequeño.
3. **Cierra el círculo.** Cuando algo se corrija o se revise, di qué se ha integrado y enlaza el commit o el PR. Quien te ayudó lo registra, o puedes hacerlo tú mismo.

Las solicitudes que piden cómputo deben indicar **la tarea, el uso previsto y qué se considera una ejecución exitosa**. Las solicitudes sin proyecto público también valen — usa [comunidad](../../issues/new?template=community.yml) para acotar uno primero.

### Si quieres ayudar

1. **Elige una solicitud** de la [lista de ayuda buscada](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — o cualquier proyecto público que ya conozcas.
2. **Di «lo voy a mirar»** en el hilo y aclara qué planeas revisar, para que dos personas no dupliquen trabajo.
3. **Entrega en abierto.** Reproduce el problema, explica el error, revisa un PR, mejora el README, añade una prueba o envía un arreglo al proyecto upstream según sus propias reglas. Publica el resultado en el hilo con **qué cambió, cómo lo verificaste y qué sigue sin verificar**.

### Qué cuenta como contribución

| Contribución | Ejemplos |
| --- | --- |
| Pull request | Corrección de errores, funcionalidad, refactorización, corrección de dependencias o de seguridad |
| Parche | Un arreglo entregado a través de un issue cuando el proyecto upstream no acepta PRs |
| Revisión de código | Recorrido de una versión, un PR o un diseño con hallazgos concretos |
| Reproducción / verificación | Reproducir un error en tu plataforma, verificar un arreglo en un dispositivo que tienes |
| Documentación | README, tutoriales, guías de resolución de problemas, traducciones |
| Pruebas | Pruebas de regresión, arreglos de CI, comprobaciones multiplataforma |
| Cómputo | Ejecutar un experimento acotado en tu hardware libre y publicar los resultados |

---

## Contribuciones verificadas

*Las cifras en vivo están en [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [HALL_OF_FAME.md](HALL_OF_FAME.md) y [docs/index.html](docs/index.html).*

El [registro de contribuciones](CONTRIBUTIONS.md), el [Salón de la Fama](HALL_OF_FAME.md) y el [panel en vivo](docs/index.html) se generan a partir de [`data/contributions.json`](data/contributions.json) y [`data/volunteers.json`](data/volunteers.json). Nada se cuenta solo por una afirmación: cada registro enlaza a un PR, issue o commit público en el proyecto upstream.

### Cómo se cuenta

- **Fusionado** — GitHub muestra que el PR upstream está fusionado.
- **Aceptado manualmente** — el PR no se fusionó directamente, pero hay una confirmación del mantenedor o un commit upstream rastreable.
- **Abierto** — el PR upstream sigue abierto.
- **Cerrado, no aceptado** — el PR se cerró sin evidencia de adopción.
- **Aceptado = Fusionado + Aceptado manualmente.** Una prueba que pasa, una aprobación y una fusión real se verifican por separado.
- Los registros se deduplican por repositorio upstream y número de PR. Los coautores reciben crédito en cada registro que comparten; cada PR cuenta una sola vez en todo el sitio.
- Lee las [reglas completas de conteo](CONTRIBUTING.md#how-records-are-verified) y el [manual del mantenedor](docs/guides/maintainer-handbook.md).

---

## Reconocimiento: el Salón de la Fama

Cualquiera con una contribución verificada tiene un lugar en el [Salón de la Fama](HALL_OF_FAME.md), con niveles que crecen con el trabajo aceptado:

| Nivel | Qué hace falta |
| --- | --- |
| **Core Hand** (Mano fundamental) | 10 o más PRs upstream aceptados |
| **Skilled Hand** (Mano experta) | 3 o más PRs upstream aceptados |
| **Rising Hand** (Mano emergente) | 1 o más PRs upstream aceptados |
| **Newcomer** (Recién llegado) | Una revisión, reproducción, documentación, prueba o traducción verificada |
| **Voluntario registrado** | Se ha apuntado para ayudar; su primera contribución está en camino |

El reconocimiento es para quienes se presentan, no para los números de seguidores. Una revisión cuidadosa o una reproducción limpia se tratan como trabajo de primera categoría.

---

## Idiomas

Este centro está hecho para una comunidad mundial:

- READMEs: English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- Los formularios de issues aceptan cualquier idioma — escribe en el que te sientas más cómodo.
- Las traducciones de las guías y del README son bienvenidas y cuentan como contribuciones. Consulta la [guía de traducción](docs/guides/translations.md).

---

## Seguridad y reglas básicas

- **Solo enlaces públicos.** Nunca publiques claves de API, contraseñas, registros de chats privados ni código confidencial de empresas. Consulta [SECURITY.md](SECURITY.md).
- **Primero el consentimiento.** Antes de nombrar a alguien como coautor o publicar su historia, pregúntale.
- **Ayuda voluntaria, no un contrato.** Nadie promete un plazo ni una solución. Acota las solicitudes y sé amable con el tiempo de los demás.
- **Sé una persona decente.** Lee el [Código de Conducta](CODE_OF_CONDUCT.md).
- Este centro registra contribuciones y ayuda a las personas a encontrarse. El código del proyecto vive en cada repositorio upstream y sigue sus reglas y su licencia.

---

## Hoja de ruta

- **Cómputo para estudiantes** — conectar proyectos liderados por estudiantes con voluntarios que puedan ejecutar un experimento acotado o ayudar a abaratar la ejecución del diseño. Aún no está abierto; cuéntanos qué estás construyendo en [comunidad](../../issues/new?template=community.yml).
- **Tablero automático de solicitudes abiertas** — el [panel](docs/index.html) sincroniza automáticamente los issues abiertos con la etiqueta `help wanted`.
- **Perfiles de voluntarios** — una página de perfil que cada persona mantiene en [`profiles/`](profiles/), con habilidades, zona horaria e intereses actuales.
- **Más idiomas** — traducciones de la comunidad con crédito en la pared.

---

## Apoya este centro

- **Dale una estrella a este repositorio** si quieres que más proyectos de código abierto atascados encuentren una mano amiga — las estrellas son cómo los nuevos mantenedores descubren este centro.
- **Compártelo** con un proyecto o una persona a la que le pueda servir. Una publicación en tu idioma ayuda más de lo que crees.
- **Trae una contribución** — el primer registro en el libro hace que la idea sea real.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>Pedir ayuda</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>Echar una mano</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>Registrar una contribución</b></a>
</p>
