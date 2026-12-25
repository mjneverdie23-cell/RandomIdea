## Dresses a compiled map as a Jurassic canyon.
##
## Everything here is derived from the walkable grid, so editing the layout re-grows
## the scenery around it. It adds no collision: the cliffs hug the generated wall
## boxes up to head height (what you see is what stops a bullet) and only become
## ragged above that.
##
## All randomness is seeded from the map id, so the scenery is identical every run.
class_name JurassicDresser
extends Node3D

const FOLIAGE_DIR := "res://assets/models/foliage/%s.glb"
const CHUNK := 32.0
## Lattice spacing. Must divide the map's cell size.
const STEP := 1.0
## Wall rows as (fraction of cliff height, how far the rock steps back there).
const CLIFF_ROWS: Array[Vector2] = [
	Vector2(-0.03, 0.00), Vector2(0.06, 0.02), Vector2(0.15, 0.05), Vector2(0.24, 0.06), Vector2(0.32, 0.02),
	Vector2(0.35, 0.30), Vector2(0.46, 0.36), Vector2(0.55, 0.22), Vector2(0.585, 0.55), Vector2(0.70, 0.62),
	Vector2(0.79, 0.44), Vector2(0.82, 0.74), Vector2(0.92, 0.80), Vector2(1.0, 0.88),
]

var _map: CompiledMap
var _noise := FastNoiseLite.new()
var _blocks := FastNoiseLite.new()
var _rng := RandomNumberGenerator.new()
var _cols: int
var _rows: int
## Per lattice point: metres to the nearest rock (inside lanes) and to the nearest
## lane (inside rock).
var _to_rock: PackedFloat32Array
var _to_lane: PackedFloat32Array
## foliage name -> chunk key -> Array[Transform3D]
var _scatter: Dictionary = {}

func dress(compiled: CompiledMap) -> void:
	_map = compiled
	_rng.seed = hash(compiled.definition.id)
	_noise.seed = int(_rng.seed) & 0xffff
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_noise.fractal_octaves = 3
	_blocks.seed = _noise.seed
	_blocks.noise_type = FastNoiseLite.TYPE_CELLULAR
	_blocks.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE
	_blocks.frequency = 0.24
	_blocks.fractal_type = FastNoiseLite.FRACTAL_NONE
	_cols = int(round(compiled.cols * compiled.cell_size / STEP))
	_rows = int(round(compiled.rows * compiled.cell_size / STEP))
	_to_rock = _distance_field(true)
	_to_lane = _distance_field(false)

	_build_ground()
	_build_cliff_faces()
	_build_cliff_tops()
	_build_outer_forest_floor()
	_build_occluders()
	_scatter_lane_foliage()
	_scatter_cliff_foliage()
	_flush_foliage()
	_build_site_paint()
	var skyline := JurassicSkyline.new()
	skyline.name = "Skyline"
	add_child(skyline)
	skyline.build(self, compiled.bounds)

# ------------------------------------------------------------------ lattice --
func _world(ix: int, iz: int) -> Vector2:
	return _map.origin + Vector2(ix, iz) * STEP

## Whether the lattice square with this lower corner is rock. Outside counts as rock.
func _is_rock(ix: int, iz: int) -> bool:
	if ix < 0 or iz < 0 or ix >= _cols or iz >= _rows:
		return true
	var cx := int(ix * STEP / _map.cell_size)
	var cz := int(iz * STEP / _map.cell_size)
	return _map.open_cells[cz * _map.cols + cx] == 0

func _index(ix: int, iz: int) -> int:
	return iz * (_cols + 1) + ix

## Two-pass chamfer distance over lattice points, capped at 12 m.
func _distance_field(to_rock: bool) -> PackedFloat32Array:
	var field := PackedFloat32Array()
	field.resize((_cols + 1) * (_rows + 1))
	for iz in _rows + 1:
		for ix in _cols + 1:
			var touches := false
			for corner in [Vector2i(0, 0), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1)]:
				if _is_rock(ix + corner.x, iz + corner.y) == to_rock:
					touches = true
			field[_index(ix, iz)] = 0.0 if touches else 12.0
	var forward := [Vector3(-1, 0, 1.0), Vector3(0, -1, 1.0), Vector3(-1, -1, 1.414), Vector3(1, -1, 1.414)]
	for sweep in 2:
		var direction := 1 if sweep == 0 else -1
		for row in _rows + 1:
			var iz := row if sweep == 0 else _rows - row
			for column in _cols + 1:
				var ix := column if sweep == 0 else _cols - column
				var best := field[_index(ix, iz)]
				for offset: Vector3 in forward:
					var nx := ix + int(offset.x) * direction
					var nz := iz + int(offset.y) * direction
					if nx >= 0 and nz >= 0 and nx <= _cols and nz <= _rows:
						best = minf(best, field[_index(nx, nz)] + offset.z * STEP)
				field[_index(ix, iz)] = best
	return field

## Direction from a boundary point into the rock, blended across corners.
func _into_rock(ix: int, iz: int) -> Vector2:
	var sum := Vector2.ZERO
	for dz in range(-2, 2):
		for dx in range(-2, 2):
			if _is_rock(ix + dx, iz + dz):
				sum += Vector2(dx + 0.5, dz + 0.5).normalized()
	return sum.normalized() if sum.length() > 0.05 else Vector2.ZERO

func cliff_height(position: Vector2, distance_to_lane: float = 0.0) -> float:
	return _map.definition.wall_height + 1.6 + _noise.get_noise_2d(position.x * 3.0, position.y * 3.0) * 2.6 \
		+ _noise.get_noise_2d(position.x * 11.0 + 50.0, position.y * 11.0) * 0.8 + minf(distance_to_lane, 8.0) * 0.34

func _cliff_vertex(ix: int, iz: int, row: int) -> Vector3:
	var base := _world(ix, iz)
	var height := cliff_height(base)
	var profile := CLIFF_ROWS[row]
	var y := profile.x * height
	var wild := smoothstep(2.6, 4.2, y)
	var ripple := _noise.get_noise_3d(base.x * 14.0, y * 11.0, base.y * 14.0)
	# Blocky buttresses: cellular noise gives each few metres of wall its own depth.
	var flute := _blocks.get_noise_3d(base.x, y * 0.45, base.y)
	# Never lean into the lane at body height; pull back freely above it.
	var setback := clampf(profile.y * 0.6 + 0.08 + ripple * 0.18 + flute * 0.12, -0.05, 0.26) if wild <= 0.0 \
		else clampf(profile.y + (ripple * 0.45 + flute * 0.75) * wild, -0.45 * wild, 0.95)
	var p := base + _into_rock(ix, iz) * setback
	return Vector3(p.x, y + ripple * 0.22 * wild, p.y)

# ------------------------------------------------------------------- ground --
func _build_ground() -> void:
	# Bake the distance field into a mask the shader uses to blend path into moss.
	var image := Image.create(_cols + 1, _rows + 1, false, Image.FORMAT_R8)
	for iz in _rows + 1:
		for ix in _cols + 1:
			image.set_pixel(ix, iz, Color(clampf(_to_rock[_index(ix, iz)] / 4.5, 0.0, 1.0), 0, 0))
	var material := MaterialLibrary.shader_material("ground", {
		"dirt_albedo": "dirt_albedo", "dirt_normal": "dirt_normal", "dirt_orm": "dirt_orm",
		"moss_albedo": "moss_albedo", "moss_normal": "moss_normal", "noise_map": "noise",
	}, {
		"lane_mask": ImageTexture.create_from_image(image),
		"map_rect": Vector4(_map.origin.x, _map.origin.y, _cols * STEP, _rows * STEP),
	})
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	var plane := PlaneMesh.new()
	plane.size = Vector2(_cols, _rows) * STEP
	ground.mesh = plane
	ground.material_override = material
	ground.position = _map.bounds.get_center() * Vector3(1, 0, 1)
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)

# ------------------------------------------------------------------- cliffs --
func _build_cliff_faces() -> void:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var lookup := {}

	var vertex := func(ix: int, iz: int, row: int) -> int:
		var key := Vector3i(ix, iz, row)
		if not lookup.has(key):
			lookup[key] = vertices.size()
			var at := _cliff_vertex(ix, iz, row)
			vertices.append(at)
			# Cheap occlusion: dark at the foot and under each overhang.
			var overhang := 0.62 if row in [4, 7, 10] else 1.0
			var shade := lerpf(0.50, 1.0, smoothstep(-0.2, 2.2, at.y)) * overhang
			colors.append(Color(shade, shade, shade))
		return lookup[key]

	for iz in range(0, _rows + 1):
		for ix in range(0, _cols + 1):
			# Edges running +X (between squares above/below) and +Z (left/right).
			for along_x in [true, false]:
				var a := _is_rock(ix, iz)
				var b: bool = _is_rock(ix, iz - 1) if along_x else _is_rock(ix - 1, iz)
				if a == b:
					continue
				var jx := ix + 1 if along_x else ix
				var jz := iz if along_x else iz + 1
				var flip: bool = a if along_x else b
				for row in CLIFF_ROWS.size() - 1:
					var p0: int = vertex.call(ix, iz, row)
					var p1: int = vertex.call(jx, jz, row)
					var p2: int = vertex.call(jx, jz, row + 1)
					var p3: int = vertex.call(ix, iz, row + 1)
					if flip:
						indices.append_array([p0, p1, p2, p0, p2, p3])
					else:
						indices.append_array([p0, p2, p1, p0, p3, p2])
	_add_rock_mesh("CliffFaces", vertices, colors, indices)

func _build_cliff_tops() -> void:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var lookup := {}
	var last := CLIFF_ROWS.size() - 1

	var vertex := func(ix: int, iz: int) -> int:
		var key := _index(ix, iz)
		if not lookup.has(key):
			lookup[key] = vertices.size()
			var distance := _to_lane[key]
			if distance <= 0.0:
				vertices.append(_cliff_vertex(ix, iz, last))
			else:
				var at := _world(ix, iz)
				vertices.append(Vector3(at.x, cliff_height(at, distance), at.y))
			colors.append(Color.WHITE)
		return lookup[key]

	for iz in _rows:
		for ix in _cols:
			if not _is_rock(ix, iz):
				continue
			var p0: int = vertex.call(ix, iz)
			var p1: int = vertex.call(ix + 1, iz)
			var p2: int = vertex.call(ix + 1, iz + 1)
			var p3: int = vertex.call(ix, iz + 1)
			indices.append_array([p0, p1, p2, p0, p2, p3])
	_add_rock_mesh("CliffTops", vertices, colors, indices)

## Coarse jungle floor from the map edge out to the mountains.
func _build_outer_forest_floor() -> void:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var centre := _map.bounds.get_center()
	var half := _map.bounds.size * 0.5
	var rings: Array[float] = [0.0, 6.0, 16.0, 34.0, 70.0, 140.0, 300.0]
	var segments := 72
	for ring in rings.size():
		for segment in segments + 1:
			var angle := TAU * segment / segments
			var ray := Vector2(cos(angle), sin(angle))
			# Project onto the map rectangle so the first ring meets its edge exactly.
			var edge := minf(half.x / maxf(absf(ray.x), 0.0001), half.z / maxf(absf(ray.y), 0.0001)) - 1.5
			var at := Vector2(centre.x, centre.z) + ray * (edge + rings[ring])
			var height := lerpf(cliff_height(at, 6.0) - 0.7, 2.0 + 6.0 * _noise.get_noise_2d(at.x * 0.7, at.y * 0.7), smoothstep(0.0, 60.0, rings[ring]))
			vertices.append(Vector3(at.x, height, at.y))
			colors.append(Color.WHITE)
	for ring in rings.size() - 1:
		for segment in segments:
			var a := ring * (segments + 1) + segment
			var b := a + segments + 1
			indices.append_array([a, b, b + 1, a, b + 1, a + 1])
	_add_rock_mesh("ForestFloor", vertices, colors, indices).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _add_rock_mesh(node_name: String, vertices: PackedVector3Array, colors: PackedColorArray, indices: PackedInt32Array) -> MeshInstance3D:
	# Godot winds front faces clockwise, hence (c - a) x (b - a).
	var normals := PackedVector3Array()
	normals.resize(vertices.size())
	for i in range(0, indices.size(), 3):
		var a := vertices[indices[i]]
		var normal := (vertices[indices[i + 2]] - a).cross(vertices[indices[i + 1]] - a)
		for k in 3:
			normals[indices[i + k]] += normal
	for i in normals.size():
		normals[i] = normals[i].normalized()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.material_override = cliff_material()
	add_child(instance)
	return instance

var _cliff_material: ShaderMaterial
func cliff_material() -> ShaderMaterial:
	if _cliff_material == null:
		_cliff_material = MaterialLibrary.shader_material("cliff", {
			"rock_albedo": "rock_albedo", "rock_normal": "rock_normal", "rock_orm": "rock_orm",
			"moss_albedo": "moss_albedo", "dirt_albedo": "dirt_albedo", "noise_map": "noise",
		})
	return _cliff_material

## The wall boxes hide everything behind them: a large win on a map made of canyons.
func _build_occluders() -> void:
	for solid in _map.solids:
		if solid.kind != GameEnums.PropKind.WALL:
			continue
		var occluder := OccluderInstance3D.new()
		var box := BoxOccluder3D.new()
		# Slightly inside the visible rock, so nothing is culled while still in view.
		box.size = (solid.size - Vector3(1.8, 1.0, 1.8)).max(Vector3(0.2, 0.2, 0.2))
		occluder.occluder = box
		occluder.position = solid.position - Vector3(0, 0.5, 0)
		add_child(occluder)

# ------------------------------------------------------------------ foliage --
func _place(plant: String, at: Vector3, yaw: float, size: float, tilt: float = 0.0) -> void:
	var chunk := Vector2i(int(floor(at.x / CHUNK)), int(floor(at.z / CHUNK)))
	var chunks: Dictionary = _scatter.get_or_add(plant, {})
	var list: Array = chunks.get_or_add(chunk, [])
	var turn := Basis(Vector3.UP, yaw)
	if tilt != 0.0:
		turn = turn * Basis(Vector3.RIGHT, tilt)
	list.append(Transform3D(turn.scaled(Vector3.ONE * size), at))

func _near_prop(at: Vector2, margin: float) -> bool:
	for prop in _map.definition.props:
		if prop.collidable and absf(at.x - prop.position.x) < prop.size.x * 0.5 + margin \
				and absf(at.y - prop.position.z) < prop.size.z * 0.5 + margin:
			return true
	return false

## Low plants only, hugging the cliffs: they dress the lane without hiding a player.
func _scatter_lane_foliage() -> void:
	for iz in _rows + 1:
		for ix in _cols + 1:
			var distance := _to_rock[_index(ix, iz)]
			var at := _world(ix, iz) + Vector2(_rng.randf_range(-0.45, 0.45), _rng.randf_range(-0.45, 0.45))
			var clump := _noise.get_noise_2d(at.x * 5.0, at.y * 5.0 + 300.0)
			if distance <= 0.0:
				# Boundary point: push clear of the rock.
				var out := -_into_rock(ix, iz)
				if out == Vector2.ZERO:
					continue
				at = _world(ix, iz) + out * _rng.randf_range(0.25, 0.55)
				if _near_prop(at, 0.3):
					continue
				var pick := _rng.randf()
				if pick < 0.30 + clump * 0.3:
					_place("fern_a" if _rng.randf() < 0.55 else "fern_b", _ground(at), _rng.randf_range(0, TAU), _rng.randf_range(0.6, 1.0))
				elif pick < 0.36:
					_place("horsetail", _ground(at), _rng.randf_range(0, TAU), _rng.randf_range(0.55, 0.85))
				elif pick < 0.62:
					_place("grass_a", _ground(at), _rng.randf_range(0, TAU), _rng.randf_range(0.7, 1.1))
			elif distance < 2.6 and not _near_prop(at, 0.15):
				if _rng.randf() < 0.60 - distance * 0.16 + clump * 0.5:
					_place("grass_a", _ground(at), _rng.randf_range(0, TAU), _rng.randf_range(0.5, 0.9))
			elif distance >= 2.6 and _rng.randf() < 0.03 + maxf(0.0, clump) * 0.35 and not _near_prop(at, 0.2):
				_place("grass_a", _ground(at), _rng.randf_range(0, TAU), _rng.randf_range(0.35, 0.6))

func _ground(at: Vector2) -> Vector3:
	return Vector3(at.x, -0.02, at.y)

func _scatter_cliff_foliage() -> void:
	var last := CLIFF_ROWS.size() - 1
	for iz in range(0, _rows + 1):
		for ix in range(0, _cols + 1):
			var distance := _to_lane[_index(ix, iz)]
			var base := _world(ix, iz)
			if distance <= 0.0:
				var out := -_into_rock(ix, iz)
				if out == Vector2.ZERO:
					continue
				var rim := _cliff_vertex(ix, iz, last)
				var facing := atan2(out.x, out.y)
				var pick := _rng.randf()
				if pick < 0.13:
					_place("vine", rim + Vector3(out.x * 0.55, -0.1, out.y * 0.55), facing, _rng.randf_range(0.8, 1.4))
				elif pick < 0.36:
					_place("fern_a", rim + Vector3(0, -0.1, 0), _rng.randf_range(0, TAU), _rng.randf_range(1.0, 1.7))
				elif pick < 0.46:
					_place("bush", rim + Vector3(0, -0.2, 0), _rng.randf_range(0, TAU), _rng.randf_range(0.8, 1.3))
				if _rng.randf() < 0.10:
					# Ferns rooted on the ledges halfway up.
					var ledge := _cliff_vertex(ix, iz, 8)
					_place("fern_b", ledge, facing, _rng.randf_range(0.7, 1.1), 0.5)
				continue
			var at := base + Vector2(_rng.randf_range(-0.5, 0.5), _rng.randf_range(-0.5, 0.5))
			var top := Vector3(at.x, cliff_height(at, distance) - 0.15, at.y)
			var roll := _rng.randf()
			if distance >= 2.0:
				if roll < 0.030:
					_place("conifer", top, _rng.randf_range(0, TAU), _rng.randf_range(0.65, 1.25))
				elif roll < 0.048:
					_place("ginkgo", top, _rng.randf_range(0, TAU), _rng.randf_range(0.7, 1.15))
				elif roll < 0.070:
					_place("tree_fern", top, _rng.randf_range(0, TAU), _rng.randf_range(0.8, 1.3))
			if distance < 5.0 and roll > 0.88:
				_place(["fern_a", "bush", "cycad"][_rng.randi_range(0, 2)], top, _rng.randf_range(0, TAU), _rng.randf_range(1.0, 1.7))
	# A treeline outside the playable bounds, so the canyon sits in a jungle.
	var centre := _map.bounds.get_center()
	for i in 260:
		var angle := _rng.randf_range(0, TAU)
		var ray := Vector2(cos(angle), sin(angle))
		var edge := minf(_map.bounds.size.x * 0.5 / maxf(absf(ray.x), 0.0001), _map.bounds.size.z * 0.5 / maxf(absf(ray.y), 0.0001))
		var spread := _rng.randf()
		var at := Vector2(centre.x, centre.z) + ray * (edge + 2.0 + spread * 26.0)
		_place("conifer" if _rng.randf() < 0.7 else "ginkgo", Vector3(at.x, cliff_height(at, 6.0) - 1.5 - spread * 3.0, at.y),
			_rng.randf_range(0, TAU), _rng.randf_range(1.0, 1.7))

## One MultiMesh per plant and 32 m chunk: few draw calls, still cullable.
func _flush_foliage() -> void:
	var root := Node3D.new()
	root.name = "Foliage"
	add_child(root)
	for plant: String in _scatter:
		var mesh := MaterialLibrary.mesh(FOLIAGE_DIR % plant)
		var is_tree := plant in ["conifer", "ginkgo", "tree_fern"]
		for chunk in _scatter[plant]:
			var transforms: Array = _scatter[plant][chunk]
			# Shuffled, so thinning the density setting removes plants evenly.
			for i in range(transforms.size() - 1, 0, -1):
				var j := _rng.randi_range(0, i)
				var swap: Transform3D = transforms[i]
				transforms[i] = transforms[j]
				transforms[j] = swap
			var multimesh := MultiMesh.new()
			multimesh.transform_format = MultiMesh.TRANSFORM_3D
			multimesh.mesh = mesh
			multimesh.instance_count = transforms.size()
			for i in transforms.size():
				multimesh.set_instance_transform(i, transforms[i])
			var instance := MultiMeshInstance3D.new()
			instance.multimesh = multimesh
			instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if is_tree and _casts_into_map(chunk) \
				else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if plant in ["grass_a", "fern_b", "horsetail"]:
				instance.visibility_range_end = 58.0 if plant == "grass_a" else 80.0
				instance.visibility_range_end_margin = 8.0
				instance.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			if not is_tree:
				# GraphicsSettings thins these with the foliage density option.
				instance.add_to_group("thinnable_foliage")
			root.add_child(instance)
	_scatter.clear()

## Trees beyond the map edge never shade a lane, so they skip the shadow pass.
func _casts_into_map(chunk: Vector2i) -> bool:
	var rect := Rect2(_map.origin, Vector2(_cols, _rows) * STEP)
	return rect.intersects(Rect2(Vector2(chunk) * CHUNK, Vector2.ONE * CHUNK))

func _build_site_paint() -> void:
	for site in _map.definition.bomb_sites:
		var file := "site_%s" % String(site.id).to_lower()
		if not ResourceLoader.exists("%s/%s.webp" % [MaterialLibrary.TEXTURE_DIR, file]):
			continue
		var quad := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(6.5, 6.5)
		quad.mesh = plane
		var material := StandardMaterial3D.new()
		material.albedo_texture = MaterialLibrary.texture(file)
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.roughness = 1.0
		quad.material_override = material
		quad.name = "SitePaint%s" % site.id
		# Turned to read upright for attackers walking north.
		quad.position = site.plant_point + Vector3(0, 0.02, 0)
		quad.rotation.y = PI
		quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(quad)
