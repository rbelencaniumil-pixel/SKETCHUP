# Gardenia | Estilo Kids — Diagnostico de posiciones reales del modelo
# Autocontenido: se pega directo en la Consola de Ruby de SketchUp Pro.
# Solo LEE el modelo, no modifica nada.
#
# Imprime:
#   - El bounding box de todo el modelo (ancho X, fondo Y, alto Z, centro)
#   - La posicion del grupo "Meson_Caja_Compacto_85x50x80cm" (si existe),
#     en coordenadas absolutas y tambien relativa al centro del modelo en Y
#     (el mismo "offset" que usan CORTE_C_OFFSET_Y en
#     scripts/planos_planta_cortes_fachada.rb y MESON_CENTRO_Y_M en
#     scripts/generar_lamina_dxf.py)
#   - Lo mismo para cualquier grupo "Luces_LED_Techo"
#
# Copia el resultado de la consola y pegalo de vuelta en el chat para que
# los cortes/elevaciones y la lamina DXF se ajusten a tu modelo real.

module GardeniaDiagnostico
  def self.buscar_grupo(entities, nombre)
    entities.grep(Sketchup::Group).find { |g| g.name == nombre }
  end

  def self.run
    model = Sketchup.active_model
    caja = model.bounds
    cx, cy, cz = caja.center.x, caja.center.y, caja.center.z

    puts "=== MODELO (bounding box completo) ==="
    puts "Ancho (X): #{caja.width.to_cm.round(1)} cm"
    puts "Fondo (Y): #{caja.depth.to_cm.round(1)} cm"
    puts "Alto  (Z): #{caja.height.to_cm.round(1)} cm"
    puts "Centro: (#{cx.to_cm.round(1)}, #{cy.to_cm.round(1)}, #{cz.to_cm.round(1)}) cm"
    puts "Min: (#{caja.min.x.to_cm.round(1)}, #{caja.min.y.to_cm.round(1)}, #{caja.min.z.to_cm.round(1)}) cm"
    puts "Max: (#{caja.max.x.to_cm.round(1)}, #{caja.max.y.to_cm.round(1)}, #{caja.max.z.to_cm.round(1)}) cm"

    meson = buscar_grupo(model.active_entities, 'Meson_Caja_Compacto_85x50x80cm')
    puts ""
    if meson
      mb = meson.bounds
      mcy = mb.center.y
      puts "=== Meson_Caja_Compacto_85x50x80cm ==="
      puts "Centro meson: (#{mb.center.x.to_cm.round(1)}, #{mcy.to_cm.round(1)}, #{mb.center.z.to_cm.round(1)}) cm"
      puts "Offset Y respecto al centro del modelo (= CORTE_C_OFFSET_Y / MESON_CENTRO_Y_M): #{(mcy - cy).to_cm.round(1)} cm"
    else
      puts "No se encontro un grupo llamado 'Meson_Caja_Compacto_85x50x80cm' en el nivel activo."
      puts "(Si lo creaste dentro de otro grupo/componente, entra a ese contexto antes de correr esto.)"
    end

    luces = buscar_grupo(model.active_entities, 'Luces_LED_Techo')
    puts ""
    if luces
      lb = luces.bounds
      puts "=== Luces_LED_Techo ==="
      puts "Centro grupo luces: (#{lb.center.x.to_cm.round(1)}, #{lb.center.y.to_cm.round(1)}, #{lb.center.z.to_cm.round(1)}) cm"
      puts "Altura minima/maxima de luces (Z): #{lb.min.z.to_cm.round(1)} a #{lb.max.z.to_cm.round(1)} cm"
    else
      puts "No se encontro un grupo llamado 'Luces_LED_Techo' en el nivel activo."
    end

    puts ""
    puts "EXITO: diagnostico impreso arriba. No se modifico el modelo."
  end
end

GardeniaDiagnostico.run
