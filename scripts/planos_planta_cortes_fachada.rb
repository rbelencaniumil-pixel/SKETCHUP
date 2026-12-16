# Gardenia | Estilo Kids — Planimetria completa para la entrega a Mall Vivo El Centro
# Autocontenido: se pega directo en la Consola de Ruby de SketchUp Pro.
#
# Genera TODAS las escenas que pide la entrega ("planos de arquitectura
# acotados: plantas, cortes y elevaciones, con materialidad y terminaciones",
# segun el manual del mall), a partir del bounding box real de todo lo que
# hay en el modelo:
#
#   PLANTAS (cortes horizontales):
#   - "Planta"             -> layout general + mobiliario, corte a 1.30m  + cotas ancho/profundidad
#   - "Planta_Cielo"        -> cielo falso + luminarias (Ambiental/Focal/Ornamental + emergencia)
#   - "Planta_Pavimentos"   -> zonificacion de terminacion de piso (pavimento homogeneo)
#
#   CORTES (verticales, estructurales):
#   - "Corte_A-A"  -> transversal, normal Y, pasa por el eje ROJO (Y=0)      + cotas alto/ancho
#   - "Corte_B-B"  -> longitudinal, normal X, pasa por el eje VERDE (X=0)   + cotas alto/profundidad
#   - "Corte_C-C"  -> transversal adicional, pasa por el MESON/mueble principal
#                     (altura de atencion accesible, Ley 20.422 / OGUC 4.1.7.5)
#
#   Los cortes A-A y B-B quedan exactamente sobre los ejes rojo y verde de
#   SketchUp (X=0 / Y=0), por eso es importante que el modelo este centrado
#   en el origen. Corte_C-C se autoconfigura: si existe un grupo llamado
#   'Meson_Caja_Compacto_85x50x80cm' en el modelo, corta justo por su centro;
#   si no, usa CORTE_C_OFFSET_Y_RESPALDO.
#
#   ELEVACIONES:
#   - "Fachada_Frontal"           -> elevacion de acceso (sin corte): transparencia >=70%,
#                                    letrero, film antiexplosivo en vidrios
#   - "Elevacion_Interior_Fondo"  -> muro de fondo (zona de espejos/estaciones): terminaciones
#                                    y film antiexplosivo en espejos
#   - "Elevacion_Interior_Izquierda" / "Elevacion_Interior_Derecha" -> muros laterales
#                                    (sobretabique, mobiliario adosado)
#
# CADA ESCENA MUESTRA SOLO SUS PROPIOS CORTES/COTAS: el plano de seccion y las
# cotas de cada escena se guardan en una Tag ("Anot_<NombreEscena>") propia,
# que se deja visible solo en esa escena y oculta en las demas. Asi, al cambiar
# de pestaña no se ven mezclados los cortes/cotas de otras vistas.
#
# El script es RE-EJECUTABLE: al correrlo de nuevo borra los cortes, cotas,
# tags y escenas que haya creado una corrida anterior (de este mismo script)
# antes de regenerar todo, para no ir acumulando duplicados.
#
# Cada escena queda lista para exportar: selecciona su pestaña y
# File > Export > 2D Graphic... > formato DWG o DXF.
#
# Antes de exportar, en cada escena conviene elegir un Style limpio
# (Window > Default Tray > Styles > "Hidden Line" o similar, sin sombras ni texturas).
#
# Si tu "fachada principal" no mira hacia -Y, cambia EJE_FACHADA_FRONTAL a :x mas abajo.
# "Planta_Cielo" queda como vista Top normal: para usarla como Reflected Ceiling
# Plan (RCP) de verdad, en AutoCAD reflejala horizontalmente (mirror en X) antes
# de imprimir — es la convencion estandar de planta de cielo.
#
# Si al mirar una escena la ves en 3D/inclinada: la moviste con Orbitar. Haz
# clic de nuevo en su pestaña para volver a la camara exacta que guardo el
# script (las pestañas de escena siempre restauran su propia camara).

module GardeniaPlanos
  ALTURA_CORTE_PLANTA = 130.cm   # alto del corte horizontal de planta (tipico: 1.20 - 1.50 m)
  MARGEN_CIELO = 15.cm           # separacion desde el techo real para el corte de Planta_Cielo
  MARGEN_PAVIMENTO = 2.cm        # separacion desde el piso real para el corte de Planta_Pavimentos
  EJE_FACHADA_FRONTAL = :y       # :y si la fachada principal mira hacia -Y, :x si mira hacia -X
  MARGEN_COTA = 40.cm            # separacion entre el modelo y la linea de cota

  # Nombre del grupo de mueble principal (ver scripts/meson_caja_compacto.rb):
  # si existe en el modelo, Corte_C-C se autoconfigura para pasar EXACTO por
  # su centro. Si no se encuentra, usa este valor de respaldo (metros desde
  # el centro del modelo, eje Y).
  NOMBRE_MUEBLE_PRINCIPAL = 'Meson_Caja_Compacto_85x50x80cm'
  CORTE_C_OFFSET_Y_RESPALDO = -230.cm

  # Separacion de las elevaciones interiores respecto del muro real: el plano
  # de corte se ubica a esta distancia DELANTE del muro, para que la vista
  # muestre el muro y lo que esta adosado a el, sin lo que hay mas adelante.
  OFFSET_ELEVACION_INTERIOR = 15.cm

  PREFIJO_TAG = 'Anot_'
  NOMBRES_ESCENAS = [
    'Planta', 'Planta_Cielo', 'Planta_Pavimentos',
    'Corte_A-A', 'Corte_B-B', 'Corte_C-C',
    'Fachada_Frontal',
    'Elevacion_Interior_Fondo', 'Elevacion_Interior_Izquierda', 'Elevacion_Interior_Derecha',
  ].freeze

  def self.crear_seccion(entities, nombre, punto, normal)
    sp = entities.add_section_plane([punto, normal])
    sp.name = nombre
    sp.activate
    sp
  end

  def self.vista_orto(eye, target, up)
    view = Sketchup.active_model.active_view
    view.camera = Sketchup::Camera.new(eye, target, up, false) # false = proyeccion paralela (sin perspectiva)
    view.zoom_extents
  end

  def self.acotar(entities, p1, p2, offset)
    entities.add_dimension_linear(p1, p2, offset)
  end

  # Busca un grupo por nombre en todo el modelo (recursivo, entra a grupos
  # anidados) para no depender de en que contexto se creo originalmente.
  def self.buscar_grupo_recursivo(entities, nombre)
    entities.each do |e|
      next unless e.is_a?(Sketchup::Group)
      return e if e.name == nombre
      encontrado = buscar_grupo_recursivo(e.entities, nombre)
      return encontrado if encontrado
    end
    nil
  end

  # Borra lo que haya quedado de una corrida anterior de este script: los
  # planos de corte y cotas que creamos (en cualquier tag), las escenas con
  # los mismos nombres, y las tags "Anot_*" ya vacias. No toca el resto del
  # modelo (muebles, luces, paredes, etc.).
  def self.limpiar_ejecucion_anterior(model)
    ents = model.active_entities
    a_borrar = ents.select { |e| e.is_a?(Sketchup::SectionPlane) || e.is_a?(Sketchup::DimensionLinear) }
    ents.erase_entities(a_borrar) unless a_borrar.empty?

    NOMBRES_ESCENAS.each do |nombre|
      pagina = model.pages[nombre]
      model.pages.erase(pagina) if pagina
    end

    tags_viejas = model.layers.select { |l| l.name.start_with?(PREFIJO_TAG) }
    tags_viejas.each { |t| model.layers.remove(t, true) }
  end

  # Asigna 'elementos' (plano de corte + cotas de ESTA escena) a su propia
  # tag, deja visible solo esa tag (oculta las demas "Anot_*") y guarda la
  # escena: asi cada pestaña solo muestra su propio corte/cotas.
  def self.finalizar_escena(model, tags, nombre, elementos)
    tag = tags[nombre]
    elementos.compact.each { |e| e.layer = tag }
    tags.each_value { |t| t.visible = false }
    tag.visible = true
    model.pages.add(nombre)
  end

  def self.run
    model = Sketchup.active_model
    entities = model.active_entities
    model.start_operation('Generar Planta, Cortes y Fachada con cotas', true)

    limpiar_ejecucion_anterior(model)

    tags = {}
    NOMBRES_ESCENAS.each { |n| tags[n] = model.layers.add("#{PREFIJO_TAG}#{n}") }
    tags.each_value { |t| t.visible = false }

    caja = model.bounds
    cx, cy, cz = caja.center.x, caja.center.y, caja.center.z
    xmin, xmax = caja.min.x, caja.max.x
    ymin, ymax = caja.min.y, caja.max.y
    zmin, zmax = caja.min.z, caja.max.z
    mayor = [caja.width, caja.depth, caja.height].max
    dist = mayor * 4 + 5.m

    # ---------- 1) PLANTA ----------
    z_planta = zmin + ALTURA_CORTE_PLANTA
    sp = crear_seccion(entities, 'Corte_Planta', Geom::Point3d.new(cx, cy, z_planta), Z_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, cy, zmax + dist),
      Geom::Point3d.new(cx, cy, z_planta),
      Y_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_planta), Geom::Point3d.new(xmax, ymin, z_planta),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_planta), Geom::Point3d.new(xmin, ymax, z_planta),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Planta', [sp, d1, d2])

    # ---------- 1b) PLANTA_CIELO (corte horizontal alto, cielo falso + luminarias) ----------
    z_cielo = zmax - MARGEN_CIELO
    sp = crear_seccion(entities, 'Corte_Planta_Cielo', Geom::Point3d.new(cx, cy, z_cielo), Z_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, cy, zmax + dist),
      Geom::Point3d.new(cx, cy, z_cielo),
      Y_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_cielo), Geom::Point3d.new(xmax, ymin, z_cielo),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_cielo), Geom::Point3d.new(xmin, ymax, z_cielo),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Planta_Cielo', [sp, d1, d2])

    # ---------- 1c) PLANTA_PAVIMENTOS (corte horizontal muy bajo, zonificacion de piso) ----------
    z_pav = zmin + MARGEN_PAVIMENTO
    sp = crear_seccion(entities, 'Corte_Planta_Pavimentos', Geom::Point3d.new(cx, cy, z_pav), Z_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, cy, zmax + dist),
      Geom::Point3d.new(cx, cy, z_pav),
      Y_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_pav), Geom::Point3d.new(xmax, ymin, z_pav),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_pav), Geom::Point3d.new(xmin, ymax, z_pav),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Planta_Pavimentos', [sp, d1, d2])

    # ---------- 2) CORTE A-A (plano vertical normal Y, pasa por el eje ROJO: Y=0) ----------
    sp = crear_seccion(entities, 'Corte_A-A', Geom::Point3d.new(cx, 0, cz), Y_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, ymin - dist, cz),
      Geom::Point3d.new(cx, 0, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, 0, zmin), Geom::Point3d.new(xmax, 0, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, 0, zmin), Geom::Point3d.new(xmin, 0, zmax),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Corte_A-A', [sp, d1, d2])

    # ---------- 3) CORTE B-B (plano vertical normal X, pasa por el eje VERDE: X=0) ----------
    sp = crear_seccion(entities, 'Corte_B-B', Geom::Point3d.new(0, cy, cz), X_AXIS)
    vista_orto(
      Geom::Point3d.new(xmax + dist, cy, cz),
      Geom::Point3d.new(0, cy, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(0, ymin, zmin), Geom::Point3d.new(0, ymax, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(0, ymin, zmin), Geom::Point3d.new(0, ymin, zmax),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    finalizar_escena(model, tags, 'Corte_B-B', [sp, d1, d2])

    # ---------- 3b) CORTE C-C (transversal adicional, pasa por el meson/mueble principal) ----------
    mueble_principal = buscar_grupo_recursivo(model.entities, NOMBRE_MUEBLE_PRINCIPAL)
    if mueble_principal
      y_corte_c = mueble_principal.bounds.center.y
      puts "Corte_C-C: se encontro '#{NOMBRE_MUEBLE_PRINCIPAL}', usando su posicion real (Y=#{y_corte_c.to_cm.round(1)} cm)."
    else
      y_corte_c = cy + CORTE_C_OFFSET_Y_RESPALDO
      puts "Corte_C-C: no se encontro '#{NOMBRE_MUEBLE_PRINCIPAL}', usando CORTE_C_OFFSET_Y_RESPALDO (Y=#{y_corte_c.to_cm.round(1)} cm)."
    end
    sp = crear_seccion(entities, 'Corte_C-C', Geom::Point3d.new(cx, y_corte_c, cz), Y_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, ymin - dist, cz),
      Geom::Point3d.new(cx, y_corte_c, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, y_corte_c, zmin), Geom::Point3d.new(xmax, y_corte_c, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, y_corte_c, zmin), Geom::Point3d.new(xmin, y_corte_c, zmax),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Corte_C-C', [sp, d1, d2])

    # ---------- 4) FACHADA (elevacion, sin corte) ----------
    if EJE_FACHADA_FRONTAL == :y
      eye_fachada = Geom::Point3d.new(cx, ymin - dist, cz)
      p0          = Geom::Point3d.new(xmin, ymin, zmin)
      p_ancho     = Geom::Point3d.new(xmax, ymin, zmin)
      p_alto      = Geom::Point3d.new(xmin, ymin, zmax)
      off_ancho   = Geom::Vector3d.new(0, 0, -MARGEN_COTA)
      off_alto    = Geom::Vector3d.new(-MARGEN_COTA, 0, 0)
    else
      eye_fachada = Geom::Point3d.new(xmax + dist, cy, cz)
      p0          = Geom::Point3d.new(xmax, ymin, zmin)
      p_ancho     = Geom::Point3d.new(xmax, ymax, zmin)
      p_alto      = Geom::Point3d.new(xmax, ymin, zmax)
      off_ancho   = Geom::Vector3d.new(0, 0, -MARGEN_COTA)
      off_alto    = Geom::Vector3d.new(0, -MARGEN_COTA, 0)
    end

    vista_orto(eye_fachada, Geom::Point3d.new(cx, cy, cz), Z_AXIS)
    d1 = acotar(entities, p0, p_ancho, off_ancho)
    d2 = acotar(entities, p0, p_alto, off_alto)
    finalizar_escena(model, tags, 'Fachada_Frontal', [d1, d2]) # sin plano de corte (elevacion directa)

    # ---------- 5) ELEVACIONES INTERIORES (muro de fondo + muros laterales) ----------
    # Corte justo delante de cada muro: oculta lo que hay mas adelante y deja
    # ver el muro y lo adosado a el (espejos, estanterias, mobiliario fijo).

    # 5a) Muro de fondo (normalmente donde van los espejos/estaciones de corte)
    y_fondo = ymax - OFFSET_ELEVACION_INTERIOR
    sp = crear_seccion(entities, 'Corte_Elevacion_Fondo', Geom::Point3d.new(cx, y_fondo, cz), Y_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, ymin - dist, cz),
      Geom::Point3d.new(cx, y_fondo, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(xmin, y_fondo, zmin), Geom::Point3d.new(xmax, y_fondo, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(xmin, y_fondo, zmin), Geom::Point3d.new(xmin, y_fondo, zmax),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    finalizar_escena(model, tags, 'Elevacion_Interior_Fondo', [sp, d1, d2])

    # 5b) Muro lateral izquierdo (sobretabique / mobiliario adosado)
    x_izq = xmin + OFFSET_ELEVACION_INTERIOR
    sp = crear_seccion(entities, 'Corte_Elevacion_Izquierda', Geom::Point3d.new(x_izq, cy, cz), X_AXIS)
    vista_orto(
      Geom::Point3d.new(xmax + dist, cy, cz),
      Geom::Point3d.new(x_izq, cy, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(x_izq, ymin, zmin), Geom::Point3d.new(x_izq, ymax, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(x_izq, ymin, zmin), Geom::Point3d.new(x_izq, ymin, zmax),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    finalizar_escena(model, tags, 'Elevacion_Interior_Izquierda', [sp, d1, d2])

    # 5c) Muro lateral derecho (sobretabique / mobiliario adosado)
    x_der = xmax - OFFSET_ELEVACION_INTERIOR
    sp = crear_seccion(entities, 'Corte_Elevacion_Derecha', Geom::Point3d.new(x_der, cy, cz), X_AXIS)
    vista_orto(
      Geom::Point3d.new(xmin - dist, cy, cz),
      Geom::Point3d.new(x_der, cy, cz),
      Z_AXIS
    )
    d1 = acotar(entities,
      Geom::Point3d.new(x_der, ymin, zmin), Geom::Point3d.new(x_der, ymax, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    d2 = acotar(entities,
      Geom::Point3d.new(x_der, ymin, zmin), Geom::Point3d.new(x_der, ymin, zmax),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    finalizar_escena(model, tags, 'Elevacion_Interior_Derecha', [sp, d1, d2])

    model.commit_operation
    puts "EXITO: 10 escenas creadas (cada una con su propio corte/cotas aislado en su tag):"
    puts "  Plantas: Planta, Planta_Cielo, Planta_Pavimentos"
    puts "  Cortes:  Corte_A-A, Corte_B-B, Corte_C-C"
    puts "  Elevaciones: Fachada_Frontal, Elevacion_Interior_Fondo, Elevacion_Interior_Izquierda, Elevacion_Interior_Derecha"
    puts "Si una escena se ve en 3D/inclinada, haz clic de nuevo en su pestaña (la moviste con Orbitar)."
    puts "Siguiente: en cada pestaña de escena, elige un Style tipo 'Hidden Line' y usa File > Export > 2D Graphic > DWG/DXF."
  end
end

GardeniaPlanos.run
