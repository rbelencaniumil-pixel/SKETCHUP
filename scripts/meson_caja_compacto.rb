model = Sketchup.active_model
entities = model.active_entities
materials = model.materials

model.start_operation('Crear Meson Caja Compacto 85x50x80cm', true)

def mc_mat(materials, name, r, g, b, alpha = 1.0)
  mat = materials[name] || materials.add(name)
  mat.color = Sketchup::Color.new(r, g, b)
  mat.alpha = alpha
  mat
end

def mc_round_rect_xy(x0, y0, w, d, r, z, segs = 8)
  r = [r, w * 0.45, d * 0.45].min
  r = 0.2.cm if r < 0.2.cm
  pts = []

  c1 = Geom::Point3d.new(x0 + r, y0 + r, z)
  (0..segs).each do |i|
    a = Math::PI + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c1.x + r * Math.cos(a), c1.y + r * Math.sin(a), z)
  end

  c2 = Geom::Point3d.new(x0 + w - r, y0 + r, z)
  (0..segs).each do |i|
    a = (3.0 * Math::PI / 2.0) + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c2.x + r * Math.cos(a), c2.y + r * Math.sin(a), z)
  end

  c3 = Geom::Point3d.new(x0 + w - r, y0 + d - r, z)
  (0..segs).each do |i|
    a = 0.0 + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c3.x + r * Math.cos(a), c3.y + r * Math.sin(a), z)
  end

  c4 = Geom::Point3d.new(x0 + r, y0 + d - r, z)
  (0..segs).each do |i|
    a = (Math::PI / 2.0) + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c4.x + r * Math.cos(a), c4.y + r * Math.sin(a), z)
  end

  pts
end

def mc_round_rect_xz(x0, y_plane, z0, w, h, r, segs = 8)
  r = [r, w * 0.45, h * 0.45].min
  r = 0.2.cm if r < 0.2.cm
  pts = []

  c1 = Geom::Point3d.new(x0 + r, y_plane, z0 + r)
  (0..segs).each do |i|
    a = Math::PI + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c1.x + r * Math.cos(a), y_plane, c1.z + r * Math.sin(a))
  end

  c2 = Geom::Point3d.new(x0 + w - r, y_plane, z0 + r)
  (0..segs).each do |i|
    a = (3.0 * Math::PI / 2.0) + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c2.x + r * Math.cos(a), y_plane, c2.z + r * Math.sin(a))
  end

  c3 = Geom::Point3d.new(x0 + w - r, y_plane, z0 + h - r)
  (0..segs).each do |i|
    a = 0.0 + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c3.x + r * Math.cos(a), y_plane, c3.z + r * Math.sin(a))
  end

  c4 = Geom::Point3d.new(x0 + r, y_plane, z0 + h - r)
  (0..segs).each do |i|
    a = (Math::PI / 2.0) + (Math::PI / 2.0) * (i.to_f / segs)
    pts << Geom::Point3d.new(c4.x + r * Math.cos(a), y_plane, c4.z + r * Math.sin(a))
  end

  pts
end

def mc_smooth_edges(group, angle_deg = 38.0)
  return unless group && group.valid?
  group.entities.grep(Sketchup::Edge).each do |e|
    next unless e && e.valid? && e.faces.length == 2
    if e.faces[0].normal.angle_between(e.faces[1].normal) < angle_deg.degrees
      e.soft = true
      e.smooth = true
    end
  end
end

def mc_extrude_z(parent_ent, pts, h, mat, smooth = true)
  return if h.abs < 1e-4
  sub = parent_ent.add_group
  f = sub.entities.add_face(pts)
  return unless f && f.valid? && f.area > 1e-4
  f.reverse! if (h > 0 && f.normal.z < 0) || (h < 0 && f.normal.z > 0)
  f.pushpull(h.abs)
  sub.entities.grep(Sketchup::Face).each { |face| face.material = mat }
  mc_smooth_edges(sub) if smooth
  sub
end

def mc_extrude_y(parent_ent, pts, thick_y, mat, smooth = true)
  return if thick_y.abs < 1e-4
  sub = parent_ent.add_group
  f = sub.entities.add_face(pts)
  return unless f && f.valid? && f.area > 1e-4
  vec = Geom::Vector3d.new(0, -thick_y.abs, 0)
  f.reverse! if f.normal.dot(vec) < 0
  f.pushpull(vec.length)
  sub.entities.grep(Sketchup::Face).each { |face| face.material = mat }
  mc_smooth_edges(sub) if smooth
  sub
end

def mc_add_box(parent_ent, x0, y0, z0, w, d, h, mat, smooth = true)
  pts = mc_round_rect_xy(x0, y0, w, d, 2.5.cm, z0, 6)
  mc_extrude_z(parent_ent, pts, h, mat, smooth)
end

# Recorre recursivamente todo lo que hay dentro de 'container' (un grupo) y repinta
# cada cara: si mira hacia arriba (la superficie/mesón) -> mat_superficie,
# si no (frentes, laterales, parte de atrás, zócalo = "alrededor del modelo") -> mat_lateral.
# Las caras que ya tengan un material de la lista mat_excluir (ej. las tiras LED) no se tocan.
def mc_wrap_blanco_sobre_madera(container, mat_lateral, mat_superficie, mat_excluir = [])
  ents = container.is_a?(Sketchup::Group) ? container.entities : container
  ents.each do |e|
    if e.is_a?(Sketchup::Group)
      mc_wrap_blanco_sobre_madera(e, mat_lateral, mat_superficie, mat_excluir)
    elsif e.is_a?(Sketchup::Face)
      next if mat_excluir.include?(e.material)
      if e.normal.z > 0.5
        e.material = mat_superficie
      else
        e.material = mat_lateral
      end
    end
  end
end

mat_madera_clara  = mc_mat(materials, 'Caja_Madera_Clara', 205, 166, 122)
mat_blanco_calido = mc_mat(materials, 'Caja_Blanco_Calido', 249, 247, 243)
mat_led_calido    = mc_mat(materials, 'Caja_LED_Calido', 255, 240, 205, 0.85)
mat_equipo_oscuro = mc_mat(materials, 'Caja_Equipo_POS', 58, 62, 68)
mat_pantalla_pos  = mc_mat(materials, 'Caja_Pantalla_POS', 238, 244, 250)

ancho_total = 85.0.cm
prof_total  = 50.0.cm
alto_total  = 80.0.cm
alto_zocalo = 10.0.cm
van_ancho   = 80.0.cm
van_alto    = 70.0.cm
radio_min   = 2.5.cm

x_start = -ancho_total / 2.0
y_frente = -prof_total

grupo = entities.add_group
grupo.name = 'Meson_Caja_Compacto_85x50x80cm'
ge = grupo.entities

# --- Cuerpo del mueble: todo lo que se pinta madera (superficie) / blanco (alrededor) ---
cuerpo = ge.add_group
cuerpo.name = 'Cuerpo_Blanco_Madera'
ce = cuerpo.entities

w_lado = (ancho_total - van_ancho) / 2.0
mc_extrude_z(ce, mc_round_rect_xy(x_start, y_frente, w_lado, prof_total, radio_min, 0.0, 6), alto_total, mat_madera_clara, true)
mc_extrude_z(ce, mc_round_rect_xy(x_start + ancho_total - w_lado, y_frente, w_lado, prof_total, radio_min, 0.0, 6), alto_total, mat_madera_clara, true)

mc_extrude_y(ce, mc_round_rect_xz(x_start + w_lado, 0.0, 0.0, van_ancho, van_alto, radio_min, 6), 2.5.cm, mat_madera_clara, true)

w_col = 17.5.cm
z_col_bot = alto_zocalo
h_col_fluted = 44.0.cm
h_col_top_cap = alto_total - (z_col_bot + h_col_fluted)

mc_extrude_z(ce, mc_round_rect_xy(x_start + w_lado, y_frente, w_col, prof_total, 4.0.cm, 0.0, 8), alto_zocalo, mat_madera_clara, true)
mc_extrude_z(ce, mc_round_rect_xy(x_start + ancho_total - w_lado - w_col, y_frente, w_col, prof_total, 4.0.cm, 0.0, 8), alto_zocalo, mat_madera_clara, true)

mc_extrude_z(ce, mc_round_rect_xy(x_start + w_lado + 0.4.cm, y_frente + 0.4.cm, w_col - 0.8.cm, prof_total - 0.8.cm, 3.5.cm, alto_zocalo, 8), 1.2.cm, mat_led_calido, true)

n_flutes = 5
w_flute = (w_col - 1.0.cm) / n_flutes.to_f
[x_start + w_lado + 0.5.cm, x_start + ancho_total - w_lado - w_col + 0.5.cm].each do |x_c|
  (0...n_flutes).each do |i|
    xf = x_c + i * w_flute + 0.15.cm
    pts_f = mc_round_rect_xy(xf, y_frente + 0.5.cm, w_flute - 0.3.cm, prof_total - 1.0.cm, radio_min, alto_zocalo + 1.2.cm, 6)
    mc_extrude_z(ce, pts_f, h_col_fluted - 1.2.cm, mat_blanco_calido, true)
  end
  mc_extrude_z(ce, mc_round_rect_xy(x_c, y_frente + 0.5.cm, w_col - 1.0.cm, prof_total - 1.0.cm, 3.5.cm, alto_zocalo + h_col_fluted), 1.0.cm, mat_led_calido, true)
  mc_extrude_z(ce, mc_round_rect_xy(x_c - 0.5.cm, y_frente, w_col, prof_total, 4.0.cm, alto_zocalo + h_col_fluted + 1.0.cm, 8), h_col_top_cap - 1.0.cm, mat_madera_clara, true)
end

x_cen = x_start + w_lado + w_col
w_cen = ancho_total - 2.0 * (w_lado + w_col)
mc_extrude_z(ce, mc_round_rect_xy(x_cen, y_frente, w_cen, prof_total, radio_min, van_alto, 6), 3.0.cm, mat_madera_clara, true)
mc_extrude_z(ce, mc_round_rect_xy(x_cen, y_frente, w_cen, prof_total, radio_min, van_alto + 3.0.cm, 6), 7.0.cm, mat_madera_clara, true)

# Repinta todo el cuerpo: blanco "alrededor" (frentes/laterales/atrás/zócalo), madera solo en la superficie de arriba.
mc_wrap_blanco_sobre_madera(cuerpo, mat_blanco_calido, mat_madera_clara, [mat_led_calido])

# --- Equipo sobre el mesón: no se toca con el repintado anterior ---
z_sup_cen = van_alto + 10.0.cm
mc_add_box(ge, -11.cm, -30.cm, z_sup_cen, 8.cm, 8.cm, 1.5.cm, mat_equipo_oscuro, true)
mc_add_box(ge, -8.cm, -27.5.cm, z_sup_cen + 1.5.cm, 2.5.cm, 3.cm, 10.cm, mat_equipo_oscuro, true)
mc_add_box(ge, -16.cm, -28.cm, z_sup_cen + 11.5.cm, 18.cm, 2.5.cm, 13.cm, mat_equipo_oscuro, true)
mc_add_box(ge, -15.cm, -28.3.cm, z_sup_cen + 12.5.cm, 16.cm, 0.5.cm, 11.cm, mat_pantalla_pos, true)

mc_add_box(ge, 9.cm, -28.cm, z_sup_cen, 11.cm, 13.cm, 10.cm, mat_equipo_oscuro, true)

mc_add_box(ge, 1.cm, -36.cm, z_sup_cen, 7.cm, 9.cm, 2.5.cm, mat_equipo_oscuro, true)

model.commit_operation
puts "EXITO: Meson_Caja_Compacto_85x50x80cm creado."
