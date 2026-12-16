#!/usr/bin/env python3
"""
Genera la lamina base (DXF) del Local 019 [Tm] - Mall Vivo El Centro,
para el proyecto Peluqueria Estilo Kids.

Combina:
  - La geometria y cotas OFICIALES del local, leidas de la Ficha Tecnica
    del mall (CCVEC_019_Tm_03, v.03, 03-ene-2020): planta, cortes y
    fachada de acceso, con sus niveles y factibilidades.
  - Cuadros/zonas marcadas para insertar ahi el export DWG/DXF de las
    escenas de SketchUp (Planta, Corte_A-A, Corte_B-B, Fachada_Frontal)
    generadas por scripts/planos_planta_cortes_fachada.rb, una vez que
    se exporten desde SketchUp Pro.
  - Un cuadro de titulo con los datos del proyecto y notas normativas
    clave del Manual de Arquitectura y Especialidades del mall.

Todo el dibujo se construye en milimetros (1 unidad DXF = 1 mm) tal como
se veria impreso en una lamina ISO A1 (841 x 594 mm), para poder abrirlo
directo en AutoCAD y trazarlo a escala 1:1.

IMPORTANTE: las medidas del local provienen de la ficha tecnica oficial,
que el propio mall marca como REFERENCIALES. Deben verificarse en terreno
y contra el DWG oficial antes de construir.
"""

import ezdxf
from ezdxf.enums import TextEntityAlignment

# ---------------------------------------------------------------------------
# 1) DATOS OFICIALES - Ficha Tecnica Local 019 [Tm], Mall Vivo El Centro
# ---------------------------------------------------------------------------

PROYECTO = "PELUQUERIA ESTILO KIDS"
MALL = "MALL VIVO EL CENTRO"
LOCAL = "LOCAL 019 [Tm]"
AREA_M2 = 40.5

ANCHO_ACCESO_M = 3.65          # vano libre de acceso (Elevacion Acceso / Planta)
PROFUNDIDAD_EJE_05_01_M = 9.73  # eje 05 (pasillo) a eje 01 (columna calle)
PROYECCION_VIDRIO_M = 0.30      # de eje 01 a la linea de vidrio hacia la calle
PROFUNDIDAD_TOTAL_M = PROFUNDIDAD_EJE_05_01_M + PROYECCION_VIDRIO_M  # 10.03 m

NPT_LOCAL_M = 1.43               # sobre Nivel Subte 1 (+-0.00), por escalera de 8 peldanos
ALTURAS_CORTE = [
    ("Nv-INF:VIGA PRE-MARCO", 3.40),
    ("Nv-INF:CENEFA-MALL", 3.60),
    ("Nv:CIELO-MALL", 4.10),
    ("Nv:BAJO LOSA LOCAL", 5.15),
]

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

# Escenas de SketchUp a insertar (scripts/planos_planta_cortes_fachada.rb)
ESCENA_PLANTA = "Planta"
ESCENA_CORTE_AA = "Corte_A-A"
ESCENA_CORTE_BB = "Corte_B-B"
ESCENA_FACHADA = "Fachada_Frontal"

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
    "MARCO": 7,       # blanco/negro
    "CUADRO_TITULO": 7,
    "TEXTO": 7,
    "BASE_OFICIAL": 5,    # azul: geometria oficial del mall (no modificable)
    "COTAS_OFICIAL": 5,
    "EJES": 1,            # rojo: ejes 05 / 01
    "ZONA_DISENO": 3,     # verde: zona a insertar diseno SketchUp
    "NOTAS": 2,           # amarillo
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


def linea(p0, p1, layer):
    msp.add_line(p0, p1, dxfattribs={"layer": layer})


def cota_horizontal(x0, x1, y, y_dim, texto_valor=None):
    dim = msp.add_linear_dim(
        base=(x0, y_dim),
        p1=(x0, y),
        p2=(x1, y),
        dimstyle="LAMINA_MM",
        override={"dimtxt": 2.2},
        dxfattribs={"layer": "COTAS_OFICIAL"},
        text=texto_valor,
    )
    dim.render()


def cota_vertical(y0, y1, x, x_dim, texto_valor=None):
    dim = msp.add_linear_dim(
        base=(x_dim, y0),
        p1=(x, y0),
        p2=(x, y1),
        angle=90,
        dimstyle="LAMINA_MM",
        override={"dimtxt": 2.2},
        dxfattribs={"layer": "COTAS_OFICIAL"},
        text=texto_valor,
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

texto((col3_x + 4, titulo_y1 - 8), "NOTAS:", altura=3.0, layer="NOTAS", color=2)
nota_lineas = []
palabras = NOTA_REFERENCIAL.split(" ")
linea_actual = ""
for palabra in palabras:
    if len(linea_actual) + len(palabra) + 1 > 95:
        nota_lineas.append(linea_actual)
        linea_actual = palabra
    else:
        linea_actual = (linea_actual + " " + palabra).strip()
if linea_actual:
    nota_lineas.append(linea_actual)
for i, ln in enumerate(nota_lineas):
    texto((col3_x + 4, titulo_y1 - 14 - i * 4.5), ln, altura=2.2, layer="NOTAS", color=2)

# ---------------------------------------------------------------------------
# 4) AREA DE NOTAS NORMATIVAS Y FACTIBILIDADES (columna derecha de la lamina)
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


# ---------------------------------------------------------------------------
# 5) VISTAS - geometria oficial + zona de insercion del diseno SketchUp
# ---------------------------------------------------------------------------

def dibujar_planta(origin):
    ox, oy = origin
    ancho = m_to_mm_dibujo(ANCHO_ACCESO_M)
    prof_eje = m_to_mm_dibujo(PROFUNDIDAD_EJE_05_01_M)
    prof_vidrio = m_to_mm_dibujo(PROYECCION_VIDRIO_M)
    prof_total = prof_eje + prof_vidrio

    # eje 05 (pasillo) abajo, eje 01 / linea de vidrio hacia arriba
    rect((ox, oy), (ox + ancho, oy + prof_eje), "BASE_OFICIAL")
    rect((ox, oy + prof_eje), (ox + ancho, oy + prof_total), "BASE_OFICIAL")

    linea((ox - 8, oy), (ox + ancho + 8, oy), "EJES")
    texto((ox + ancho + 10, oy - 1.5), "EJE 05 (pasillo)", altura=2.4, layer="EJES", color=1)
    linea((ox - 8, oy + prof_eje), (ox + ancho + 8, oy + prof_eje), "EJES")
    texto((ox + ancho + 10, oy + prof_eje - 1.5), "EJE 01 (columna calle)", altura=2.4, layer="EJES", color=1)

    cota_horizontal(ox, ox + ancho, oy - 6, oy - 14, f"{ANCHO_ACCESO_M:.2f}")
    cota_vertical(oy, oy + prof_eje, ox - 6, ox - 20, f"{PROFUNDIDAD_EJE_05_01_M:.2f}")
    cota_vertical(oy + prof_eje, oy + prof_total, ox - 6, ox - 20, f"{PROYECCION_VIDRIO_M:.2f}")

    zona_pad = 4.0
    rect(
        (ox + zona_pad, oy + zona_pad),
        (ox + ancho - zona_pad, oy + prof_eje - zona_pad),
        "ZONA_DISENO",
    )
    texto(
        (ox + ancho / 2, oy + prof_eje / 2 + 6),
        "ZONA DISENO INTERIOR",
        altura=2.6,
        layer="ZONA_DISENO",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=3,
    )
    texto(
        (ox + ancho / 2, oy + prof_eje / 2),
        f"Insertar export SketchUp",
        altura=2.2,
        layer="ZONA_DISENO",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=3,
    )
    texto(
        (ox + ancho / 2, oy + prof_eje / 2 - 6),
        f"escena '{ESCENA_PLANTA}'",
        altura=2.2,
        layer="ZONA_DISENO",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=3,
    )
    texto(
        (ox + ancho / 2, oy - 24),
        f"PLANTA ARQUITECTURA  -  {AREA_M2} m2  -  Esc. 1:{ESCALA}",
        altura=3.0,
        layer="TEXTO",
        align=TextEntityAlignment.MIDDLE_CENTER,
    )
    texto(
        (ox + ancho / 2, oy + prof_total + 10),
        "Nota: esquina hacia calle presenta quiebre segun ficha oficial;",
        altura=2.0,
        layer="NOTAS",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=2,
    )
    texto(
        (ox + ancho / 2, oy + prof_total + 5.5),
        "verificar geometria exacta contra DWG oficial del mall.",
        altura=2.0,
        layer="NOTAS",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=2,
    )
    return ancho, prof_total


def dibujar_corte(origin, ancho_m, nombre_vista, escena, eje_label_izq, eje_label_der):
    ox, oy = origin
    ancho = m_to_mm_dibujo(ancho_m)
    h_total = m_to_mm_dibujo(ALTURAS_CORTE[-1][1])

    rect((ox, oy), (ox + ancho, oy + h_total), "BASE_OFICIAL")

    for nombre, h_m in ALTURAS_CORTE:
        y = oy + m_to_mm_dibujo(h_m)
        linea((ox - 6, y), (ox + ancho + 6, y), "EJES")
        texto((ox + ancho + 8, y - 1.3), f"+{h_m:.2f}  {nombre}", altura=2.0, layer="EJES", color=1)

    cota_vertical(oy, oy + h_total, ox - 6, ox - 20, f"{ALTURAS_CORTE[-1][1]:.2f}")
    cota_horizontal(ox, ox + ancho, oy - 6, oy - 14, f"{ancho_m:.2f}")

    zona_pad = 4.0
    rect((ox + zona_pad, oy + zona_pad), (ox + ancho - zona_pad, oy + h_total - zona_pad), "ZONA_DISENO")
    texto(
        (ox + ancho / 2, oy + h_total / 2 + 4),
        "ZONA DISENO",
        altura=2.4,
        layer="ZONA_DISENO",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=3,
    )
    texto(
        (ox + ancho / 2, oy + h_total / 2 - 2),
        f"insertar escena '{escena}'",
        altura=2.0,
        layer="ZONA_DISENO",
        align=TextEntityAlignment.MIDDLE_CENTER,
        color=3,
    )

    texto((ox, oy - 24), f"{nombre_vista}  -  Esc. 1:{ESCALA}", altura=3.0, layer="TEXTO")
    return ancho, h_total


# --- posiciones en la lamina (dentro del area de dibujo, sobre el cuadro de titulo) ---
dibujo_x0 = MARGEN + 25
dibujo_y0 = titulo_y1 + 35
espacio = 35

planta_w, planta_h = dibujar_planta((dibujo_x0, dibujo_y0))

corte_aa_x = dibujo_x0 + planta_w + espacio + 20
corte_aa_y = dibujo_y0
corte_aa_w, corte_aa_h = dibujar_corte(
    (corte_aa_x, corte_aa_y),
    PROFUNDIDAD_TOTAL_M,
    "CORTE A-A (longitudinal, eje verde Y=0)",
    ESCENA_CORTE_AA,
    "EJE 05",
    "EJE 01 / VIDRIO",
)

corte_bb_x = corte_aa_x
corte_bb_y = corte_aa_y + corte_aa_h + espacio
corte_bb_w, corte_bb_h = dibujar_corte(
    (corte_bb_x, corte_bb_y),
    ANCHO_ACCESO_M,
    "CORTE B-B (transversal, eje rojo X=0)",
    ESCENA_CORTE_BB,
    "IZQ.",
    "DER.",
)

fachada_x = corte_bb_x + corte_bb_w + espacio
fachada_y = corte_bb_y
fachada_w, fachada_h = dibujar_corte(
    (fachada_x, fachada_y),
    ANCHO_ACCESO_M,
    "FACHADA FRONTAL (elevacion acceso)",
    ESCENA_FACHADA,
    "IZQ.",
    "DER.",
)
texto(
    (fachada_x + fachada_w / 2, fachada_y - 30),
    ">=70% transparencia obligatoria - film antiexplosivo en vidrios",
    altura=2.0,
    layer="NOTAS",
    align=TextEntityAlignment.MIDDLE_CENTER,
    color=2,
)

# ---------------------------------------------------------------------------
# 6) GUARDAR
# ---------------------------------------------------------------------------

OUT_PATH = "/home/user/SKETCHUP/planos/Lamina_01_Local019_EstiloKids.dxf"
doc.saveas(OUT_PATH)
print(f"EXITO: lamina generada en {OUT_PATH}")
