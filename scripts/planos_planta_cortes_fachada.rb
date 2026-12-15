# Gardenia | Estilo Kids — Planta, Cortes y Fachada con cotas automaticas
# Autocontenido: se pega directo en la Consola de Ruby de SketchUp Pro.
#
# A partir del bounding box real de TODO lo que hay en el modelo, genera 4 escenas:
#   - "Planta"          -> corte horizontal (vista Top) + cotas de ancho y profundidad
#   - "Corte_A-A"       -> corte vertical normal Y, pasando por el eje ROJO (Y=0, vista Front) + cotas de alto y ancho
#   - "Corte_B-B"       -> corte vertical normal X, pasando por el eje VERDE (X=0, vista Right) + cotas de alto y profundidad
#
# Los cortes A-A y B-B quedan exactamente sobre los ejes rojo y verde de SketchUp
# (X=0 / Y=0), por eso es importante que el modelo este centrado en el origen.
#   - "Fachada_Frontal" -> elevacion sin corte + cotas de ancho y alto
#
# Cada escena queda lista para exportar: selecciona su pestaña y
# File > Export > 2D Graphic... > formato DWG o DXF.
#
# Antes de exportar, en cada escena conviene elegir un Style limpio
# (Window > Default Tray > Styles > "Hidden Line" o similar, sin sombras ni texturas).
#
# Si tu "fachada principal" no mira hacia -Y, cambia EJE_FACHADA_FRONTAL a :x mas abajo.

module GardeniaPlanos
  ALTURA_CORTE_PLANTA = 130.cm   # alto del corte horizontal de planta (tipico: 1.20 - 1.50 m)
  EJE_FACHADA_FRONTAL = :y       # :y si la fachada principal mira hacia -Y, :x si mira hacia -X
  MARGEN_COTA = 40.cm            # separacion entre el modelo y la linea de cota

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

  def self.run
    model = Sketchup.active_model
    entities = model.active_entities
    model.start_operation('Generar Planta, Cortes y Fachada con cotas', true)

    caja = model.bounds
    cx, cy, cz = caja.center.x, caja.center.y, caja.center.z
    xmin, xmax = caja.min.x, caja.max.x
    ymin, ymax = caja.min.y, caja.max.y
    zmin, zmax = caja.min.z, caja.max.z
    mayor = [caja.width, caja.depth, caja.height].max
    dist = mayor * 4 + 5.m

    # ---------- 1) PLANTA ----------
    z_planta = zmin + ALTURA_CORTE_PLANTA
    crear_seccion(entities, 'Corte_Planta', Geom::Point3d.new(cx, cy, z_planta), Z_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, cy, zmax + dist),
      Geom::Point3d.new(cx, cy, z_planta),
      Y_AXIS
    )
    acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_planta), Geom::Point3d.new(xmax, ymin, z_planta),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    acotar(entities,
      Geom::Point3d.new(xmin, ymin, z_planta), Geom::Point3d.new(xmin, ymax, z_planta),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    model.pages.add('Planta')

    # ---------- 2) CORTE A-A (plano vertical normal Y, pasa por el eje ROJO: Y=0) ----------
    crear_seccion(entities, 'Corte_A-A', Geom::Point3d.new(cx, 0, cz), Y_AXIS)
    vista_orto(
      Geom::Point3d.new(cx, ymin - dist, cz),
      Geom::Point3d.new(cx, 0, cz),
      Z_AXIS
    )
    acotar(entities,
      Geom::Point3d.new(xmin, 0, zmin), Geom::Point3d.new(xmax, 0, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    acotar(entities,
      Geom::Point3d.new(xmin, 0, zmin), Geom::Point3d.new(xmin, 0, zmax),
      Geom::Vector3d.new(-MARGEN_COTA, 0, 0))
    model.pages.add('Corte_A-A')

    # ---------- 3) CORTE B-B (plano vertical normal X, pasa por el eje VERDE: X=0) ----------
    crear_seccion(entities, 'Corte_B-B', Geom::Point3d.new(0, cy, cz), X_AXIS)
    vista_orto(
      Geom::Point3d.new(xmax + dist, cy, cz),
      Geom::Point3d.new(0, cy, cz),
      Z_AXIS
    )
    acotar(entities,
      Geom::Point3d.new(0, ymin, zmin), Geom::Point3d.new(0, ymax, zmin),
      Geom::Vector3d.new(0, 0, -MARGEN_COTA))
    acotar(entities,
      Geom::Point3d.new(0, ymin, zmin), Geom::Point3d.new(0, ymin, zmax),
      Geom::Vector3d.new(0, -MARGEN_COTA, 0))
    model.pages.add('Corte_B-B')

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
    acotar(entities, p0, p_ancho, off_ancho)
    acotar(entities, p0, p_alto, off_alto)
    model.pages.add('Fachada_Frontal')

    model.commit_operation
    puts "EXITO: 4 escenas creadas (Planta, Corte_A-A, Corte_B-B, Fachada_Frontal), cada una con sus cotas generales."
    puts "Siguiente: en cada pestaña de escena, elige un Style tipo 'Hidden Line' y usa File > Export > 2D Graphic > DWG/DXF."
  end
end

GardeniaPlanos.run
