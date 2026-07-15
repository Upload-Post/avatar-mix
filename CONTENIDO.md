# Contenido — vídeos Aikount

Registro de vídeos producidos con el pipeline `avatar-mix` para elegir la siguiente temática.
Slug = carpeta en `work/<slug>/`, salida en `output/<slug>.mp4` (+ `_9x16_subs.mp4` vertical).

## Línea editorial
- Cliente ideal = **gestorías/asesorías**. NO mensajes anti-gestor: la IA hace lo mecánico, un gestor revisa.
- Avatar aikount: **set multicámara camisa verde** (`config/avatar.json` → `multicam.looks`, 4 encuadres
  del mismo avatar/fondo; plan de cámaras por escena). Sustituye al look Verifactu desde el video #9.
- Datos fiscales verificados contra AEAT antes de publicar.

## Publicados

| # | Slug | Título / ángulo | Tipo | Estado |
|---|------|-----------------|------|--------|
| 1 | `launch` | Aikount, el primer agente de contabilidad español | Manifiesto / marca | ✅ |
| 2 | `mejor-ia-contabilidad` | La mejor IA para llevar tu contabilidad | Keyword genérica | ✅ |
| 3 | `verifactu` | Verifactu: qué es y a quién obliga (explicado fácil) | SEO normativa | ✅ |
| 4 | `stripe-saas` | Contabilidad de un SaaS con Stripe (IVA, comisiones, reembolsos) | Nicho vertical | ✅ |
| 5 | `modelo-303` | Modelo 303: así te lo deja preparado una IA (demo real) | SEO modelo fiscal | ✅ |
| 6 | `holded2` | Alternativas a Holded 2026 (precio real, límites) | Comparativa competidor | ✅ |
| 7 | `is-modelo200` | Impuesto de Sociedades con IA: modelo 200 (demo real) | SEO modelo fiscal | ✅ |
| 8 | `modelo-130` | Modelo 130 con IA: el pago del IRPF del autónomo (demo real) | SEO modelo fiscal | ✅ [YT](https://www.youtube.com/watch?v=X_uPalWYH-M) |
| 9 | `modelo-111` | Modelo 111 con IA: retenciones de nóminas y profesionales | SEO modelo fiscal | ✅ [YT](https://www.youtube.com/watch?v=XoDvaXwKiEM) (1er multicam) · vertical pendiente TikTok/IG |
| 1b | `launch2` | Remake del manifiesto de marca (#1) con multicam + sync voz-gráficos | Manifiesto / marca | 🎬 producido · es el vídeo del **hero de aikount.com** (public/video/demo-aikount.mp4, 720p web + VideoObject) · redes pendiente |
| 10 | `nomina` | Entiende tu nómina: bruto, neto, cotizaciones e IRPF | Educativo (sin marca en gráficos) | ✅ [YT](https://www.youtube.com/watch?v=PLif2zwHCa0) · [IG](https://www.instagram.com/reel/Dai7-fOCuAu/) · [TikTok](https://www.tiktok.com/@juancarloscaverogracia/video/7660262032855272736) · Datos Orden PJC/297/2026 |
| 11 | `claude-aikount` | Contabilidad con IA: le hablo a Claude y me lo hace todo (demo real) | Keyword SEO + tutorial (capturas reales navegador) | ✅ [YT](https://www.youtube.com/watch?v=q4ICobYoU-A) (miniatura custom ✓, API key revocada ✓) · [IG](https://www.instagram.com/reel/DanAw1vgfb7/) · TikTok en inbox (publicar desde la app) · teaser X en `output/claude-aikount-teaser.mp4` (sin publicar; X requiere reauth en Upload-Post) · embed en `/contabilidad-con-ia` y `/chatgpt-para-contabilidad` (commit 1e498f7) |
| 12 | `agente-ia` | Agente de IA para contabilidad: qué es y cómo funciona (90s) | Educativo SEO (espejo de /agente-ia-contabilidad) | ✅ [YT](https://www.youtube.com/watch?v=kLbl73CBFYo) (miniatura custom ✓) · [IG](https://www.instagram.com/reel/DavcK3vEbSb/) · [TikTok](https://www.tiktok.com/@juancarloscaverogracia/video/7662063927156591904) · embed en `/agente-ia-contabilidad` (commit 6971327) |

Demos/pruebas del pipeline (no serie pública): `skilldemo`, `skilldemo_en`, `farmacia`, `aikount`, `holdedalt`.

## Filones que funcionan
- **Modelos fiscales (demo real):** 303, 200 → falta 130, 111, 349, 390.
- **Normativa SEO** (tipo verifactu): factura electrónica 2026, Kit Digital, SII.
- **Nichos verticales** (tipo stripe-saas): ecommerce/Shopify, hostelería, Amazon FBA, freelance.
- **Comparativas competidor** (tipo holded2): Quipu, Contasimple, Declarando, Sage, A3.

## Backlog / próximos candidatos
- [x] ~~`modelo-130`~~ — HECHO (vídeo #8). Demo real sembrada en la entidad autónoma *test jc* → *Marta Ruiz Delgado* (Aikount): 6 ventas 26.000€ + 8 gastos 7.710€ → 130 2T = 3.658€.
- [x] ~~`modelo-111`~~ — HECHO (vídeo #9, pendiente publicar). Ejemplo verificado AEAT (no demo sembrada:
  faltaba AIKOUNT_TOKEN): nóminas 435€ + profesionales 15% 450€ → 111 2T = 885€.
- [ ] `factura-electronica-2026` — Ley Crea y Crece, obligatoria B2B (normativa SEO)
- [ ] `ecommerce-shopify` — contabilidad de tienda online (nicho vertical)
- [ ] `alternativas-quipu` / `alternativas-contasimple` — comparativa competidor
