# Gardenia | Estilo Kid — Paleta "Pastel Collective" + piso terrazzo
#
# Uso:
#  1. Deja este archivo .rb en la MISMA carpeta que "materiales/terrazzo_pastel_floor.png"
#     (o ajusta TEXTURE_PATH más abajo si lo mueves).
#  2. En SketchUp: Window > Ruby Console, y pega:
#       load "RUTA_COMPLETA/aplicar_paleta_pastel.rb"
#  3. Abre Window > Materiales ("In Model") y pinta con el cubo de pintura.

require 'sketchup.rb'

module GardeniaPastel
  # Colores tomados de la referencia "Pastel Collective"
  PALETTE = {
    "Pastel_Menta"    => [174, 223, 201],
    "Pastel_Coral"    => [243, 167, 154],
    "Pastel_Lavanda"  => [199, 184, 232],
    "Pastel_Amarillo" => [246, 226, 122],
    "Pastel_Celeste"  => [169, 215, 232],
    "Pastel_Durazno"  => [246, 185, 142],
    "Pastel_Rosa"     => [242, 166, 192]
  }.freeze

  TERRAZZO_NAME  = "Suelo_Terrazzo_Pastel".freeze
  TEXTURE_FILE   = "terrazzo_pastel_floor.png".freeze
  TILE_SIZE_MM   = 900 # tamaño de la baldosa de terrazzo sobre el modelo (ajustable)

  def self.script_dir
    File.dirname(__FILE__)
  end

  def self.texture_path
    # Busca primero junto al script, luego en ../materiales (si el .rb vive en /scripts)
    candidatos = [
      File.join(script_dir, TEXTURE_FILE),
      File.join(script_dir, "..", "materiales", TEXTURE_FILE)
    ]
    candidatos.find { |p| File.exist?(p) }
  end

  def self.crear_materiales_solidos
    model = Sketchup.active_model
    mats  = model.materials
    PALETTE.each do |name, rgb|
      m = mats[name] || mats.add(name)
      m.color = Sketchup::Color.new(*rgb)
    end
  end

  def self.crear_material_terrazzo
    model = Sketchup.active_model
    mats  = model.materials
    path  = texture_path

    unless path
      UI.messagebox("No encontré '#{TEXTURE_FILE}'. Ponlo junto al .rb o en una carpeta 'materiales' al lado de /scripts.")
      return
    end

    m = mats[TERRAZZO_NAME] || mats.add(TERRAZZO_NAME)
    m.texture = path
    m.texture.size = TILE_SIZE_MM.mm
  end

  def self.run
    crear_materiales_solidos
    crear_material_terrazzo
    UI.messagebox(
      "Listo. Se crearon #{PALETTE.size} colores pastel + '#{TERRAZZO_NAME}' en " \
      "Window > Materiales (pestaña 'En el modelo'). Usa el cubo de pintura para aplicarlos."
    )
  end
end

GardeniaPastel.run
