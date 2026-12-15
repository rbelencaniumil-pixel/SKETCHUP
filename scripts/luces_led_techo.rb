# Gardenia | Estilo Kids — Luces LED de techo: aros y diamantes de neon amarillo
# Autocontenido: se pega directo en la Consola de Ruby de SketchUp.
# Inspirado en luces LED flexibles en forma de circulo y cuadrado/diamante,
# colgadas del cielo con cable fino (estilo salon de juegos / shuffle board).
#
# Crea un grupo "Luces_LED_Techo" con varias figuras (circulos y un diamante)
# de distinto tamano y distinta altura de cable, repartidas segun el tamano
# real de tu modelo (usa el bounding box, no numeros fijos).
#
# Ajusta las constantes de abajo si quieres mas/menos figuras o otro color.

module GardeniaLucesLED
  MARGEN_TECHO   = 8.cm   # separa la figura un poco del techo real (para que el cable se vea)
  RADIO_TUBO     = 1.6.cm # grosor del tubo LED (nucleo)
  RADIO_HALO     = RADIO_TUBO * 1.8 # halo translucido alrededor del tubo (efecto brillo)
  RADIO_CABLE    = 0.25.cm

  COLOR_LED_CORE = [255, 210, 0]   # amarillo neon solido
  COLOR_LED_HALO = [255, 235, 140] # halo amarillo palido
  ALPHA_HALO     = 0.28
  COLOR_CABLE    = [35, 35, 35]

  # Figuras a crear: forma, radio relativo (fraccion del lado menor del local),
  # posicion relativa (fraccion de medio-ancho / medio-profundo) y alto de cable relativo.
  FIGURAS = [
    { forma: :circulo,  radio_frac: 0.16, dx: -0.30, dy:  0.20, cable_frac: 0.55 },
    { forma: :circulo,  radio_frac: 0.10, dx: -0.12, dy:  0.32, cable_frac: 0.30 },
    { forma: :diamante, radio_frac: 0.14, dx:  0.05, dy:  0.05, cable_frac: 0.70 },
    { forma: :circulo,  radio_frac: 0.12, dx:  0.28, dy: -0.10, cable_frac: 0.40 },
    { forma: :circulo,  radio_frac: 0.08, dx:  0.10, dy: -0.28, cable_frac: 0.22 },
    { forma: :cuadrado, radio_frac: 0.11, dx: -0.30, dy: -0.25, cable_frac: 0.50 }
  ].freeze

  RADIO_MIN = 15.cm
  RADIO_MAX = 70.cm
  CABLE_MIN = 10.cm
  CABLE_MAX = 110.cm

  def self.mat(materials, name, rgb, alpha = 1.0)
    m = materials[name] || materials.add(name)
    m.color = Sketchup::Color.new(*rgb)
    m.alpha = alpha
    m
  end

  def self.puntos_circulo(cx, cy, cz, radio, segs = 48)
    (0...segs).map do |i|
      a = 2 * Math::PI * i / segs
      Geom::Point3d.new(cx + radio * Math.cos(a), cy + radio * Math.sin(a), cz)
    end
  end

  def self.puntos_poligono(cx, cy, cz, radio, lados, rotacion_deg)
    (0...lados).map do |i|
      a = (2 * Math::PI * i / lados) + rotacion_deg.degrees
      Geom::Point3d.new(cx + radio * Math.cos(a), cy + radio * Math.sin(a), cz)
    end
  end

  def self.crear_tubo_led(parent_entities, pts_cerrado, radio_tubo, material, segs_perfil = 14)
    grupo = parent_entities.add_group
    ent = grupo.entities
    path = ent.add_edges(pts_cerrado)

    p0 = pts_cerrado[0]
    p1 = pts_cerrado[1]
    dir = p1 - p0
    dir.normalize!

    perfil_edges = ent.add_circle(p0, dir, radio_tubo, segs_perfil)
    cara = ent.add_face(perfil_edges)
    cara.reverse! if cara.normal.dot(dir) < 0
    cara.followme(path)

    ent.grep(Sketchup::Face).each do |f|
      f.material = material
      f.back_material = material
    end
    grupo
  end

  def self.crear_cable(parent_entities, p_abajo, z_arriba, radio_cable, material)
    grupo = parent_entities.add_group
    ent = grupo.entities
    circulo = ent.add_circle(p_abajo, Z_AXIS, radio_cable, 8)
    cara = ent.add_face(circulo)
    cara.reverse! if cara.normal.z < 0
    alto = z_arriba - p_abajo.z
    cara.pushpull(alto) if alto.abs > 0.1.mm
    ent.grep(Sketchup::Face).each do |f|
      f.material = material
      f.back_material = material
    end
    grupo
  end

  def self.crear_figura(parent_entities, forma, cx, cy, z_figura, radio, mat_core, mat_halo)
    pts = case forma
          when :circulo  then puntos_circulo(cx, cy, z_figura, radio)
          when :cuadrado then puntos_poligono(cx, cy, z_figura, radio, 4, 45.0) # lados planos (N/S/E/O)
          when :diamante then puntos_poligono(cx, cy, z_figura, radio, 4, 0.0)  # vertice arriba/abajo/lados
          else puntos_circulo(cx, cy, z_figura, radio)
          end
    pts_cerrado = pts + [pts.first]

    crear_tubo_led(parent_entities, pts_cerrado, RADIO_HALO, mat_halo, 10)
    crear_tubo_led(parent_entities, pts_cerrado, RADIO_TUBO, mat_core, 14)
  end

  def self.run
    model = Sketchup.active_model
    entities = model.active_entities
    materials = model.materials
    model.start_operation('Crear Luces LED de techo (aros y diamantes)', true)

    mat_core  = mat(materials, 'LED_Amarillo_Neon', COLOR_LED_CORE, 1.0)
    mat_halo  = mat(materials, 'LED_Amarillo_Halo', COLOR_LED_HALO, ALPHA_HALO)
    mat_cable = mat(materials, 'LED_Cable_Suspension', COLOR_CABLE, 1.0)

    caja = model.bounds
    cx, cy = caja.center.x, caja.center.y
    medio_ancho = caja.width / 2.0
    medio_fondo = caja.depth / 2.0
    z_techo = caja.max.z - MARGEN_TECHO
    lado_menor = [caja.width, caja.depth].min

    grupo_luces = entities.add_group
    grupo_luces.name = 'Luces_LED_Techo'
    ge = grupo_luces.entities

    FIGURAS.each_with_index do |spec, i|
      radio = (lado_menor * spec[:radio_frac]).clamp(RADIO_MIN, RADIO_MAX)
      cable = (lado_menor * spec[:cable_frac]).clamp(CABLE_MIN, CABLE_MAX)

      px = cx + spec[:dx] * medio_ancho
      py = cy + spec[:dy] * medio_fondo
      z_figura = z_techo - cable

      sub = ge.add_group
      sub.name = "Luz_LED_#{spec[:forma]}_#{i + 1}"
      sge = sub.entities

      crear_figura(sge, spec[:forma], px, py, z_figura, radio, mat_core, mat_halo)
      crear_cable(sge, Geom::Point3d.new(px, py, z_figura), z_techo, RADIO_CABLE, mat_cable)
    end

    model.commit_operation
    puts "EXITO: Luces_LED_Techo creado con #{FIGURAS.length} figuras (circulos/diamante/cuadrado) colgando del techo."
  end
end

GardeniaLucesLED.run
