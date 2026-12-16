#!/usr/bin/env python3
"""
Genera la lamina base (DXF) del Local 019 [Tm] - Mall Vivo El Centro,
para el proyecto Peluqueria Estilo Kids.

Combina:
  - La geometria y cotas OFICIALES del local, leidas de la Ficha Tecnica
    del mall (CCVEC_019_Tm_03, v.03, 03-ene-2020): planta, cortes y
    fachada de acceso, con sus niveles y factibilidades.
  - Un layout de diseno interior PRE-LLENADO segun la logica real de los
    scripts de SketchUp ya creados para este proyecto:
      scripts/meson_caja_compacto.rb      -> mueble meson/caja 85x50x80cm
      scripts/luces_led_techo.rb          -> 6 luminarias LED de techo
      scripts/aplicar_paleta_pastel.rb    -> paleta de 7 colores pastel
    Las posiciones de las luminarias se recalculan EXACTAMENTE con las
    mismas formulas (fracciones del bounding box) que usa el script de
    SketchUp, asumiendo que el modelo ocupa el sobre oficial del local
    (3.65 x 9.73 m, centrado en el origen). La posicion del meson es una
    propuesta de layout (no esta fijada por el script original, que la
    crea en el origen de su propia sesion de trabajo).
  - Un cuadro de titulo con los datos del proyecto y notas normativas
    clave del Manual de Arquitectura y Especialidades del mall.

Todo el dibujo se construye en milimetros (1 unidad DXF = 1 mm) tal como
se veria impreso en una lamina ISO A1 (841 x 594 mm), para poder abrirlo
directo en AutoCAD y trazarlo a escala 1:1.

IMPORTANTE: las medidas del local provienen de la ficha tecnica oficial,
que el propio mall marca como REFERENCIALES. El layout de mobiliario e
iluminacion es una PROPUESTA calculada a partir de los scripts del
proyecto, no una copia exacta del modelo vivo de SketchUp (que no es
accesible desde aqui). Ambos deben verificarse/actualizarse contra el
modelo real antes de construir.
"""

import math
import ezdxf
from ezdxf.enums import TextEntityAlignment
from ezdxf.colors import rgb2int

# ---------------------------------------------------------------------------
# 1) DATOS OFICIALES - Ficha Tecnica Local 019 [Tm], Mall Vivo El Centro
# ---------------------------------------------------------------------------

PROYECTO = "PELUQUERIA ESTILO KIDS"
MALL = "MALL VIVO EL CENTRO"
LOCAL = "LOCAL 019 [Tm]"
AREA_M2 = 40.5

ANCHO_ACCESO_M = 3.65           # vano libre de acceso (Elevacion Acceso / Planta) = ancho (X)
PROFUNDIDAD_EJE_05_01_M = 9.73   # eje 05 (pasillo/entrada) a eje 01 (columna calle) = fondo (Y)
PROYECCION_VIDRIO_M = 0.30       # de eje 01 a la linea de vidrio hacia la calle
PROFUNDIDAD_TOTAL_M = PROFUNDIDAD_EJE_05_01_M + PROYECCION_VIDRIO_M  # 10.03 m

NPT_LOCAL_M = 1.43               # sobre Nivel Subte 1 (+-0.00), por escalera de 8 peldanos
ALTURAS_CORTE = [
    ("Nv-INF:VIGA PRE-MARCO", 3.40),
    ("Nv-INF:CENEFA-MALL", 3.60),
    ("Nv:CIELO-MALL", 4.10),
    ("Nv:BAJO LOSA LOCAL", 5.15),
]
ALTURA_MAXIMA_M = ALTURAS_CORTE[-1][1]
ALTURA_CIELO_FALSO_M = 4.10       # Nv:CIELO-MALL -> usado como techo de trabajo para las luces

FACTIBILIDADES = [
    ("Agua potable", "NO"),
    ("Alcantarillado", "NO"),
    ("Condensado", "NO"),
    ("Aguas grasas", "NO"),
    ("Extincion (SPK)", "NO"),
    ("Deteccion", "SI"),
    ("Electricidad", "SI"),
    ("Clima (ductos)", "NO"),
    ("Gas", "NO"),
]

NOTAS_NORMATIVA = [
    "Sin factibilidad de rociadores (SPK): considerar extincion manual.",
    "Ruta accesible obligatoria (Ley 20.422 / OGUC Art. 4.1.7.5).",
    "Film antiexplosivo obligatorio en espejos y vidrios.",
    "Fachada: transparencia minima 70% del frente.",
    "Prohibido pintura/melamina/plastico como terminacion de fachada.",
    "Edificio de conservacion historica: no intervenir estructura del mall.",
    "Letreros de fachada: volumetricos y retroiluminados (no neon expuesto).",
]

NOTA_REFERENCIAL = (
    "Base del local segun Ficha Tecnica Oficial Mall Vivo El Centro "
    "(CCVEC_019_Tm_03, v.03, 03-ene-2020). Medidas REFERENCIALES: es "
    "obligacion del arquitecto del local rectificar medidas y "
    "factibilidades de especialidades en obra, y verificar contra el "
    "DWG oficial del mall antes de construir."
)

NOTA_DISENO = (
    "Mobiliario e iluminacion: layout PRE-LLENADO calculado a partir de "
    "los scripts Ruby del proyecto (meson_caja_compacto.rb, "
    "luces_led_techo.rb), asumiendo que el modelo SketchUp ocupa el "
    "sobre oficial del local. Es una propuesta: actualizar posiciones "
    "aqui cuando se confirmen/cambien en el modelo real."
)

# Escenas de SketchUp a insertar (scripts/planos_planta_cortes_fachada.rb)
ESCENA_PLANTA = "Planta"
ESCENA_CORTE_AA = "Corte_A-A"
ESCENA_CORTE_BB = "Corte_B-B"
ESCENA_FACHADA = "Fachada_Frontal"

# ---------------------------------------------------------------------------
# 1b) DISENO INTERIOR - recalculado desde los scripts del proyecto
# ---------------------------------------------------------------------------

# --- scripts/luces_led_techo.rb: formulas EXACTAS del script ---
LUCES_FIGURAS = [
    {"forma": "circulo",  "radio_frac": 0.16, "dx": -0.30, "dy": 0.20,  "cable_frac": 0.55},
    {"forma": "circulo",  "radio_frac": 0.10, "dx": -0.12, "dy": 0.32,  "cable_frac": 0.30},
    {"forma": "diamante", "radio_frac": 0.14, "dx": 0.05,  "dy": 0.05,  "cable_frac": 0.70},
    {"forma": "circulo",  "radio_frac": 0.12, "dx": 0.28,  "dy": -0.10, "cable_frac": 0.40},
    {"forma": "circulo",  "radio_frac": 0.08, "dx": 0.10,  "dy": -0.28, "cable_frac": 0.22},
    {"forma": "cuadrado", "radio_frac": 0.11, "dx": -0.30, "dy": -0.25, "cable_frac": 0.50},
]
RADIO_MIN_M, RADIO_MAX_M = 0.15, 0.70
CABLE_MIN_M, CABLE_MAX_M = 0.10, 1.10
MARGEN_TECHO_M = 0.08


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def calcular_luces():
    """Reproduce la logica de GardeniaLucesLED.run con los bounds oficiales
    del local (centrado en el origen, igual que el modelo de SketchUp)."""
    medio_ancho = ANCHO_ACCESO_M / 2.0
    medio_fondo = PROFUNDIDAD_EJE_05_01_M / 2.0
    lado_menor = min(ANCHO_ACCESO_M, PROFUNDIDAD_EJE_05_01_M)
    z_techo = ALTURA_CIELO_FALSO_M - MARGEN_TECHO_M

    luces = []
    for i, spec in enumerate(LUCES_FIGURAS):
        radio = clamp(lado_menor * spec["radio_frac"], RADIO_MIN_M, RADIO_MAX_M)
        cable = clamp(lado_menor * spec["cable_frac"], CABLE_MIN_M, CABLE_MAX_M)
        px = spec["dx"] * medio_ancho          # X, centro del local en 0
        py = spec["dy"] * medio_fondo          # Y, centro del local en 0 (igual que SketchUp)
        z = z_techo - cable
        luces.append({
            "id": f"L{i + 1}",
            "forma": spec["forma"],
            "px": px, "py": py, "radio": radio, "cable": cable, "z": z,
        })
    return luces, z_techo


LUCES, Z_TECHO_LUCES = calcular_luces()

# --- scripts/meson_caja_compacto.rb: dimensiones reales del mueble ---
MESON_ANCHO_M = 0.85
MESON_PROF_M = 0.50
MESON_ALTO_M = 0.80
# Posicion propuesta (el script original lo crea en el origen de su propia
# sesion de trabajo, no referenciado al sobre oficial del local): se ubica
# centrado en X, a una distancia de circulacion razonable desde el acceso.
MESON_CENTRO_Y_M = -2.3  # metros respecto al centro del local (igual convencion que las luces)

# --- scripts/aplicar_paleta_pastel.rb: paleta real de 7 colores ---
PALETA_PASTEL = [
    ("Pastel_Menta", (174, 223, 201)),
    ("Pastel_Coral", (243, 167, 154)),
    ("Pastel_Lavanda", (199, 184, 232)),
    ("Pastel_Amarillo", (246, 226, 122)),
    ("Pastel_Celeste", (169, 215, 232)),
    ("Pastel_Durazno", (246, 185, 142)),
    ("Pastel_Rosa", (242, 166, 192)),
]
COLOR_LED_RGB = (255, 210, 0)
COLOR_MOBILIARIO_RGB = (205, 166, 122)  # Caja_Madera_Clara

# ---------------------------------------------------------------------------
# 2) CONFIGURACION DE LA LAMINA (ISO A1, en mm) y escala de dibujo
# ---------------------------------------------------------------------------

SHEET_W, SHEET_H = 841.0, 594.0     # ISO A1 horizontal
MARGEN = 10.0
ESCALA = 50                          # 1:50 (mas legible que el 1:75 original)


def m_to_mm_dibujo(valor_m):
    """Convierte un largo real en metros a milimetros de papel segun ESCALA."""
    return (valor_m * 1000.0) / ESCALA


LAYERS = {
    "MARCO": 7,
    "CUADRO_TITULO": 7,
    "TEXTO": 7,
    "BASE_OFICIAL": 5,     # azul: geometria oficial del mall (no modificable)
    "COTAS_OFICIAL": 5,
    "EJES": 1,             # rojo: ejes 05 / 01
    "ZONA_DISENO": 3,      # verde: zona de referencia SketchUp
    "DISENO_MOBILIARIO": 6,  # magenta: mobiliario/iluminacion pre-llenados
    "NOTAS": 2,            # amarillo
}

doc = ezdxf.new(dxfversion="R2013")
doc.header["$INSUNITS"] = 4  # milimetros
msp = doc.modelspace()

for name, color in LAYERS.items():
    doc.layers.add(name, color=color)

dimstyle = doc.dimstyles.new("LAMINA_MM")
dimstyle.dxf.dimtxt = 2.2
dimstyle.dxf.dimasz = 1.8
dimstyle.dxf.dimexe = 1.0
dimstyle.dxf.dimexo = 0.8
dimstyle.dxf.dimdec = 2


def texto(pos, contenido, altura=3.0, layer="TEXTO", align=TextEntityAlignment.LEFT, color=None):
    attribs = {"layer": layer, "height": altura}
    if color is not None:
        attribs["color"] = color
    t = msp.add_text(contenido, dxfattribs=attribs)
    t.set_placement(pos, align=align)
    return t


def rect(p0, p1, layer, closed=True):
    x0, y0 = p0
    x1, y1 = p1
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    msp.add_lwpolyline(pts, close=closed, dxfattribs={"layer": layer})


def linea(p0, p1, layer, dashed=False):
    attribs = {"layer": layer}
    if dashed:
        attribs["linetype"] = "DASHED"
    msp.add_line(p0, p1, dxfattribs=attribs)


def circulo(centro, radio, layer, color=None):
    attribs = {"layer": layer}
    if color is not None:
        attribs["color"] = color
    msp.add_circle(centro, radio, dxfattribs=attribs)


def poligono(centro, radio, lados, rot_deg, layer, color=None):
    cx, cy = centro
    pts = []
    for i in range(lados):
        a = math.radians(rot_deg) + 2 * math.pi * i / lados
        pts.append((cx + radio * math.cos(a), cy + radio * math.sin(a)))
    attribs = {"layer": layer}
    if color is not None:
        attribs["color"] = color
    msp.add_lwpolyline(pts, close=True, dxfattribs=attribs)


def swatch(p0, lado, rgb, layer="NOTAS"):
    x0, y0 = p0
    pts = [(x0, y0), (x0 + lado, y0), (x0 + lado, y0 + lado), (x0, y0 + lado)]
    msp.add_solid(pts, dxfattribs={"layer": layer, "true_color": rgb2int(rgb)})


def cota_horizontal(x0, x1, y, y_dim, texto_valor=None):
    dim = msp.add_linear_dim(
        base=(x0, y_dim), p1=(x0, y), p2=(x1, y),
        dimstyle="LAMINA_MM", override={"dimtxt": 2.2},
        dxfattribs={"layer": "COTAS_OFICIAL"}, text=texto_valor,
    )
    dim.render()


def cota_vertical(y0, y1, x, x_dim, texto_valor=None):
    dim = msp.add_linear_dim(
        base=(x_dim, y0), p1=(x, y0), p2=(x, y1), angle=90,
        dimstyle="LAMINA_MM", override={"dimtxt": 2.2},
        dxfattribs={"layer": "COTAS_OFICIAL"}, text=texto_valor,
    )
    dim.render()


# ---------------------------------------------------------------------------
# 3) MARCO DE LA LAMINA + CUADRO DE TITULO
# ---------------------------------------------------------------------------

rect((MARGEN, MARGEN), (SHEET_W - MARGEN, SHEET_H - MARGEN), "MARCO")

TITULO_H = 55.0
titulo_y0 = MARGEN
titulo_y1 = MARGEN + TITULO_H
titulo_x0 = MARGEN
titulo_x1 = SHEET_W - MARGEN

rect((titulo_x0, titulo_y0), (titulo_x1, titulo_y1), "CUADRO_TITULO")

col1_w = 260.0
col2_w = 260.0
col1_x = titulo_x0
col2_x = titulo_x0 + col1_w
col3_x = col2_x + col2_w

linea((col2_x, titulo_y0), (col2_x, titulo_y1), "CUADRO_TITULO")
linea((col3_x, titulo_y0), (col3_x, titulo_y1), "CUADRO_TITULO")

texto((col1_x + 4, titulo_y1 - 10), PROYECTO, altura=5.0, layer="TEXTO")
texto((col1_x + 4, titulo_y1 - 20), MALL, altura=3.2, layer="TEXTO")
texto((col1_x + 4, titulo_y1 - 27), f"{LOCAL}  -  AREA {AREA_M2} m2", altura=3.2, layer="TEXTO")
texto((col1_x + 4, titulo_y1 - 36), "Revisor mall: oficina isometriK", altura=2.6, layer="TEXTO")
texto((col1_x + 4, titulo_y1 - 44), "(carlos / adriana / nora @isometrik.cl)", altura=2.6, layer="TEXTO")

texto((col2_x + 4, titulo_y1 - 10), "LAMINA: PLANTA, CORTES Y FACHADA", altura=3.4, layer="TEXTO")
texto((col2_x + 4, titulo_y1 - 18), "(ANTEPROYECTO - 1ra REVISION)", altura=3.0, layer="TEXTO")
texto((col2_x + 4, titulo_y1 - 28), f"Escala lamina: 1:{ESCALA}  (vistas indicadas)", altura=2.8, layer="TEXTO")
texto((col2_x + 4, titulo_y1 - 35), "Lamina N.: 01    Rev.: A", altura=2.8, layer="TEXTO")
texto((col2_x + 4, titulo_y1 - 42), "Fecha: 2026-12-16", altura=2.8, layer="TEXTO")
texto((col2_x + 4, titulo_y1 - 49), "Arquitecto: _______________________", altura=2.6, layer="TEXTO")


def envolver_texto(txt, max_chars=95):
    palabras = txt.split(" ")
    lineas, actual = [], ""
    for palabra in palabras:
        if len(actual) + len(palabra) + 1 > max_chars:
            lineas.append(actual)
            actual = palabra
        else:
            actual = (actual + " " + palabra).strip()
    if actual:
        lineas.append(actual)
    return lineas


texto((col3_x + 4, titulo_y1 - 8), "NOTAS:", altura=3.0, layer="NOTAS", color=2)
cy = titulo_y1 - 14
for ln in envolver_texto(NOTA_REFERENCIAL):
    texto((col3_x + 4, cy), ln, altura=2.2, layer="NOTAS", color=2)
    cy -= 4.5
cy -= 2
for ln in envolver_texto(NOTA_DISENO):
    texto((col3_x + 4, cy), ln, altura=2.2, layer="NOTAS", color=6)
    cy -= 4.5

# ---------------------------------------------------------------------------
# 4) AREA DE NOTAS NORMATIVAS, FACTIBILIDADES Y PALETA DE COLORES
# ---------------------------------------------------------------------------

notas_x0 = SHEET_W - MARGEN - 220.0
notas_y0 = titulo_y1 + 10.0
notas_y1 = SHEET_H - MARGEN - 10.0
rect((notas_x0, notas_y0), (SHEET_W - MARGEN, notas_y1), "NOTAS")

cy = notas_y1 - 10
texto((notas_x0 + 4, cy), "FACTIBILIDADES (Ficha Tecnica Oficial)", altura=3.2, layer="NOTAS", color=2)
cy -= 7
for nombre, valor in FACTIBILIDADES:
    texto((notas_x0 + 6, cy), f"{nombre}: {valor}", altura=2.6, layer="TEXTO")
    cy -= 5.2

cy -= 6
texto((notas_x0 + 4, cy), "PUNTOS NORMATIVOS CLAVE (Manual Mall)", altura=3.2, layer="NOTAS", color=2)
cy -= 7
for nota in NOTAS_NORMATIVA:
    texto((notas_x0 + 6, cy), f"- {nota}", altura=2.3, layer="TEXTO")
    cy -= 5.0

cy -= 6
texto((notas_x0 + 4, cy), "NIVELES (Corte A-A, desde NPT Local)", altura=3.2, layer="NOTAS", color=2)
cy -= 7
texto((notas_x0 + 6, cy), "NPT Local: +0.00  (Nivel Subte 1: -1.43 m, 8 peldanos)", altura=2.3, layer="TEXTO")
cy -= 5.0
for nombre, h in ALTURAS_CORTE:
    texto((notas_x0 + 6, cy), f"- {nombre}: +{h:.2f} m", altura=2.3, layer="TEXTO")
    cy -= 5.0

cy -= 6
texto((notas_x0 + 4, cy), "PALETA PASTEL (aplicar_paleta_pastel.rb)", altura=3.2, layer="NOTAS", color=2)
cy -= 8
sw_x = notas_x0 + 6
for nombre, rgb in PALETA_PASTEL:
    swatch((sw_x, cy - 3.5), 4.2, rgb)
    texto((sw_x + 6, cy - 2.0), nombre, altura=2.1, layer="TEXTO")
    cy -= 5.4
texto((notas_x0 + 6, cy - 3), "+ Suelo_Terrazzo_Pastel (textura, no mostrada en planta)", altura=2.0, layer="TEXTO")
cy -= 8

texto((notas_x0 + 4, cy), "DISENO INTERIOR PRE-LLENADO (ver Planta / Corte B-B)", altura=3.2, layer="NOTAS", color=6)
cy -= 7
texto((notas_x0 + 6, cy), f"Meson_Caja_Compacto: {MESON_ANCHO_M*100:.0f}x{MESON_PROF_M*100:.0f}x{MESON_ALTO_M*100:.0f} cm", altura=2.3, layer="TEXTO")
cy -= 5.0
texto((notas_x0 + 6, cy), "Luces_LED_Techo (L1-L6): ver radios/cables en Planta", altura=2.3, layer="TEXTO")
cy -= 5.0
for luz in LUCES:
    texto((notas_x0 + 6, cy), f"- {luz['id']} {luz['forma']}: r={luz['radio']*100:.0f}cm, cable={luz['cable']*100:.0f}cm", altura=2.1, layer="TEXTO")
    cy -= 4.6


# ---------------------------------------------------------------------------
# 5) VISTAS - geometria oficial + layout interior pre-llenado
# ---------------------------------------------------------------------------

def dibujar_planta(origin):
    ox, oy = origin
    ancho = m_to_mm_dibujo(ANCHO_ACCESO_M)
    prof_eje = m_to_mm_dibujo(PROFUNDIDAD_EJE_05_01_M)
    prof_vidrio = m_to_mm_dibujo(PROYECCION_VIDRIO_M)
    prof_total = prof_eje + prof_vidrio

    # origen local (SketchUp): X centrado en el ancho, Y=0 al centro del fondo
    # (misma convencion que meson_caja_compacto.rb / luces_led_techo.rb)
    cx_mm = ox + ancho / 2.0
    cy_mm = oy + prof_eje / 2.0

    def pto_local(x_m, y_m):
        return (cx_mm + m_to_mm_dibujo(x_m), cy_mm + m_to_mm_dibujo(y_m))

    # eje 05 (pasillo/entrada) abajo, eje 01 / linea de vidrio hacia arriba
    rect((ox, oy), (ox + ancho, oy + prof_eje), "BASE_OFICIAL")
    rect((ox, oy + prof_eje), (ox + ancho, oy + prof_total), "BASE_OFICIAL")

    linea((ox - 8, oy), (ox + ancho + 8, oy), "EJES")
    texto((ox + ancho + 10, oy - 1.5), "EJE 05 (pasillo / entrada)", altura=2.4, layer="EJES", color=1)
    linea((ox - 8, oy + prof_eje), (ox + ancho + 8, oy + prof_eje), "EJES")
    texto((ox + ancho + 10, oy + prof_eje - 1.5), "EJE 01 (columna calle)", altura=2.4, layer="EJES", color=1)

    cota_horizontal(ox, ox + ancho, oy - 6, oy - 14, f"{ANCHO_ACCESO_M:.2f}")
    cota_vertical(oy, oy + prof_eje, ox - 6, ox - 20, f"{PROFUNDIDAD_EJE_05_01_M:.2f}")
    cota_vertical(oy + prof_eje, oy + prof_total, ox - 6, ox - 20, f"{PROYECCION_VIDRIO_M:.2f}")

    # --- Meson_Caja_Compacto (propuesta de layout, ver meson_caja_compacto.rb) ---
    mx0 = -MESON_ANCHO_M / 2.0
    mx1 = MESON_ANCHO_M / 2.0
    my0 = MESON_CENTRO_Y_M - MESON_PROF_M / 2.0
    my1 = MESON_CENTRO_Y_M + MESON_PROF_M / 2.0
    p0 = pto_local(mx0, my0)
    p1 = pto_local(mx1, my1)
    rect(p0, p1, "DISENO_MOBILIARIO")
    cxm, cym = pto_local(0, MESON_CENTRO_Y_M)
    texto((cxm, cym + 1.5), "MESON CAJA", altura=2.0, layer="DISENO_MOBILIARIO",
          align=TextEntityAlignment.MIDDLE_CENTER, color=6)
    texto((cxm, cym - 2.5), f"{MESON_ANCHO_M*100:.0f}x{MESON_PROF_M*100:.0f} cm", altura=1.7, layer="DISENO_MOBILIARIO",
          align=TextEntityAlignment.MIDDLE_CENTER, color=6)

    # --- Luces_LED_Techo (L1-L6), ver luces_led_techo.rb ---
    for luz in LUCES:
        centro = pto_local(luz["px"], luz["py"])
        radio_mm = m_to_mm_dibujo(luz["radio"])
        if luz["forma"] == "circulo":
            circulo(centro, radio_mm, "DISENO_MOBILIARIO", color=2)
        elif luz["forma"] == "diamante":
            poligono(centro, radio_mm, 4, 0.0, "DISENO_MOBILIARIO", color=2)
        else:  # cuadrado
            poligono(centro, radio_mm, 4, 45.0, "DISENO_MOBILIARIO", color=2)
        circulo(centro, 1.2, "DISENO_MOBILIARIO", color=2)
        texto((centro[0] + radio_mm + 2, centro[1]), luz["id"], altura=2.0, layer="DISENO_MOBILIARIO", color=2)

    texto(
        (ox + ancho / 2, oy - 24),
        f"PLANTA ARQUITECTURA  -  {AREA_M2} m2  -  Esc. 1:{ESCALA}",
        altura=3.0, layer="TEXTO", align=TextEntityAlignment.MIDDLE_CENTER,
    )
    texto(
        (ox + ancho / 2, oy + prof_total + 10),
        "Nota: esquina hacia calle presenta quiebre segun ficha oficial;",
        altura=2.0, layer="NOTAS", align=TextEntityAlignment.MIDDLE_CENTER, color=2,
    )
    texto(
        (ox + ancho / 2, oy + prof_total + 5.5),
        "verificar geometria exacta contra DWG oficial del mall.",
        altura=2.0, layer="NOTAS", align=TextEntityAlignment.MIDDLE_CENTER, color=2,
    )
    return ancho, prof_total


def dibujar_corte_transversal(origin, nombre_vista, escena):
    """Corte A-A: plano Y=0, muestra ANCHO (X) x ALTURA (Z)."""
    ox, oy = origin
    ancho = m_to_mm_dibujo(ANCHO_ACCESO_M)
    h_total = m_to_mm_dibujo(ALTURA_MAXIMA_M)

    rect((ox, oy), (ox + ancho, oy + h_total), "BASE_OFICIAL")

    for nombre, h_m in ALTURAS_CORTE:
        y = oy + m_to_mm_dibujo(h_m)
        linea((ox - 6, y), (ox + ancho + 6, y), "EJES")
        texto((ox + ancho + 8, y - 1.3), f"+{h_m:.2f}  {nombre}", altura=2.0, layer="EJES", color=1)

    cota_vertical(oy, oy + h_total, ox - 6, ox - 20, f"{ALTURA_MAXIMA_M:.2f}")
    cota_horizontal(ox, ox + ancho, oy - 6, oy - 14, f"{ANCHO_ACCESO_M:.2f}")

    texto((ox + ancho / 2, oy + h_total / 2), "Corte transversal (Y=0)", altura=2.4, layer="TEXTO",
          align=TextEntityAlignment.MIDDLE_CENTER)
    texto((ox + ancho / 2, oy + h_total / 2 - 6), "ver Planta / Corte B-B para mobiliario", altura=2.0,
          layer="NOTAS", align=TextEntityAlignment.MIDDLE_CENTER, color=2)
    texto((ox + ancho / 2, oy + h_total / 2 - 11), f"(escena SketchUp: '{escena}')", altura=1.9,
          layer="ZONA_DISENO", align=TextEntityAlignment.MIDDLE_CENTER, color=3)

    texto((ox, oy - 24), f"{nombre_vista}  -  Esc. 1:{ESCALA}", altura=3.0, layer="TEXTO")
    return ancho, h_total


def dibujar_corte_longitudinal(origin, nombre_vista, escena):
    """Corte B-B: plano X=0, muestra PROFUNDIDAD (Y, eje05->eje01->vidrio) x ALTURA (Z)."""
    ox, oy = origin
    prof_eje = m_to_mm_dibujo(PROFUNDIDAD_EJE_05_01_M)
    prof_vidrio = m_to_mm_dibujo(PROYECCION_VIDRIO_M)
    prof_total = prof_eje + prof_vidrio
    h_total = m_to_mm_dibujo(ALTURA_MAXIMA_M)

    rect((ox, oy), (ox + prof_eje, oy + h_total), "BASE_OFICIAL")
    rect((ox + prof_eje, oy), (ox + prof_total, oy + h_total), "BASE_OFICIAL")

    for nombre, h_m in ALTURAS_CORTE:
        y = oy + m_to_mm_dibujo(h_m)
        linea((ox - 6, y), (ox + prof_total + 6, y), "EJES")
        texto((ox + prof_total + 8, y - 1.3), f"+{h_m:.2f}  {nombre}", altura=2.0, layer="EJES", color=1)

    cota_vertical(oy, oy + h_total, ox - 6, ox - 20, f"{ALTURA_MAXIMA_M:.2f}")
    cota_horizontal(ox, ox + prof_eje, oy - 6, oy - 14, f"{PROFUNDIDAD_EJE_05_01_M:.2f}")
    cota_horizontal(ox + prof_eje, ox + prof_total, oy - 6, oy - 14, f"{PROYECCION_VIDRIO_M:.2f}")

    # origen local Y=0 esta al centro del tramo eje05->eje01
    cx0_mm = ox + prof_eje / 2.0

    def pto_local(y_m, z_m):
        return (cx0_mm + m_to_mm_dibujo(y_m), oy + m_to_mm_dibujo(z_m))

    # --- Meson_Caja_Compacto: su rango en X (-42.5cm a +42.5cm) incluye X=0,
    #     por lo que queda cortado por este plano ---
    my0 = MESON_CENTRO_Y_M - MESON_PROF_M / 2.0
    my1 = MESON_CENTRO_Y_M + MESON_PROF_M / 2.0
    p0 = pto_local(my0, 0.0)
    p1 = pto_local(my1, MESON_ALTO_M)
    rect(p0, p1, "DISENO_MOBILIARIO")
    cxm, cym = pto_local(MESON_CENTRO_Y_M, MESON_ALTO_M / 2.0)
    texto((cxm, cym), "MESON\nCAJA", altura=1.8, layer="DISENO_MOBILIARIO",
          align=TextEntityAlignment.MIDDLE_CENTER, color=6)

    # --- Luces_LED_Techo proyectadas (linea de cable + simbolo), discontinuas
    #     porque la mayoria no esta exactamente en X=0 (se muestran "al fondo") ---
    z_techo_mm = h_total  # referencia visual: parten desde el nivel de cielo falso dibujado abajo
    z_cielo_mm = m_to_mm_dibujo(ALTURA_CIELO_FALSO_M)
    for luz in LUCES:
        p_fig = pto_local(luz["py"], luz["z"])
        p_techo = (p_fig[0], oy + z_cielo_mm)
        linea(p_fig, p_techo, "DISENO_MOBILIARIO", dashed=True)
        radio_mm = max(m_to_mm_dibujo(luz["radio"]) * 0.5, 2.0)  # simbolo reducido en seccion
        circulo(p_fig, radio_mm, "DISENO_MOBILIARIO", color=2)
        texto((p_fig[0], p_fig[1] - radio_mm - 3), luz["id"], altura=1.7, layer="DISENO_MOBILIARIO",
              align=TextEntityAlignment.MIDDLE_CENTER, color=2)

    texto((ox, oy - 24), f"{nombre_vista}  -  Esc. 1:{ESCALA}", altura=3.0, layer="TEXTO")
    texto((ox, oy + h_total + 6), f"(escena SketchUp: '{escena}')", altura=1.9, layer="ZONA_DISENO", color=3)
    return prof_total, h_total


def dibujar_fachada(origin, nombre_vista, escena):
    ox, oy = origin
    ancho = m_to_mm_dibujo(ANCHO_ACCESO_M)
    h_total = m_to_mm_dibujo(ALTURA_MAXIMA_M)

    rect((ox, oy), (ox + ancho, oy + h_total), "BASE_OFICIAL")
    for nombre, h_m in ALTURAS_CORTE:
        y = oy + m_to_mm_dibujo(h_m)
        linea((ox - 6, y), (ox + ancho + 6, y), "EJES")
        texto((ox + ancho + 8, y - 1.3), f"+{h_m:.2f}  {nombre}", altura=2.0, layer="EJES", color=1)

    cota_vertical(oy, oy + h_total, ox - 6, ox - 20, f"{ALTURA_MAXIMA_M:.2f}")
    cota_horizontal(ox, ox + ancho, oy - 6, oy - 14, f"{ANCHO_ACCESO_M:.2f}")

    # vano vidriado (>=70% de transparencia obligatoria)
    pad = m_to_mm_dibujo(0.10)
    rect((ox + pad, oy + pad), (ox + ancho - pad, oy + m_to_mm_dibujo(ALTURAS_CORTE[1][1]) - pad), "ZONA_DISENO")
    texto((ox + ancho / 2, oy + h_total / 2), "VANO VIDRIADO", altura=2.2, layer="ZONA_DISENO",
          align=TextEntityAlignment.MIDDLE_CENTER, color=3)
    texto((ox + ancho / 2, oy + h_total / 2 - 5), ">=70% transparencia + film antiexplosivo", altura=1.8,
          layer="NOTAS", align=TextEntityAlignment.MIDDLE_CENTER, color=2)

    texto((ox, oy - 24), f"{nombre_vista}  -  Esc. 1:{ESCALA}", altura=3.0, layer="TEXTO")
    texto((ox, oy + h_total + 6), f"(escena SketchUp: '{escena}')", altura=1.9, layer="ZONA_DISENO", color=3)
    return ancho, h_total


# --- posiciones en la lamina (dentro del area de dibujo, sobre el cuadro de titulo) ---
dibujo_x0 = MARGEN + 25
dibujo_y0 = titulo_y1 + 35
espacio = 35

corte_bb_x = dibujo_x0
corte_bb_y = dibujo_y0
corte_bb_w, corte_bb_h = dibujar_corte_longitudinal(
    (corte_bb_x, corte_bb_y), "CORTE B-B (longitudinal, eje verde X=0)", ESCENA_CORTE_BB
)

planta_x = corte_bb_x
planta_y = corte_bb_y + corte_bb_h + espacio + 25
planta_w, planta_h = dibujar_planta((planta_x, planta_y))

corte_aa_x = corte_bb_x + corte_bb_w + espacio
corte_aa_y = corte_bb_y
corte_aa_w, corte_aa_h = dibujar_corte_transversal(
    (corte_aa_x, corte_aa_y), "CORTE A-A (transversal, eje rojo Y=0)", ESCENA_CORTE_AA
)

fachada_x = corte_aa_x + corte_aa_w + espacio
fachada_y = corte_bb_y
fachada_w, fachada_h = dibujar_fachada(
    (fachada_x, fachada_y), "FACHADA FRONTAL (elevacion acceso)", ESCENA_FACHADA
)

# ---------------------------------------------------------------------------
# 6) GUARDAR
# ---------------------------------------------------------------------------

OUT_PATH = "/home/user/SKETCHUP/planos/Lamina_01_Local019_EstiloKids.dxf"
doc.saveas(OUT_PATH)
print(f"EXITO: lamina generada en {OUT_PATH}")
print(f"Luces calculadas (z techo trabajo = {Z_TECHO_LUCES:.2f} m):")
for luz in LUCES:
    print(f"  {luz['id']} {luz['forma']}: x={luz['px']:.2f} y={luz['py']:.2f} r={luz['radio']:.2f} cable={luz['cable']:.2f} z={luz['z']:.2f}")
