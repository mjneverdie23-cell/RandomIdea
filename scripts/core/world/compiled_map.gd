## The runtime form of a MapDefinition.
##
## Rasterises the authored walkable areas onto a grid, turns every cell that is
## NOT walkable into merged wall boxes, and builds a NavigationMesh from the same
## grid. Because walls are derived from the walkable space, a map cannot contain
## an accidental gap between two rooms - and bots understand any map you author
## without a single hand-placed waypoint.
class_name CompiledMap
extends RefCounted

## How far paths stay from walls. Must exceed the widest class hitbox radius, or that
## dinosaur grinds against every corner it is sent around.
const NAV_CLEARANCE := 0.75
## Steps higher than this split the floor: nobody walks up them, and the way round is a ramp.
const LEDGE_HEIGHT := 0.5

var definition: MapDefinition
var cell_size: float = 2.0
var cols: int = 0
var rows: int = 0
## World-space (x, z) of cell (0, 0).
var origin: Vector2 = Vector2.ZERO
var bounds: AABB = AABB()
## 1 = inside an authored area.
var open_cells: PackedByteArray = PackedByteArray()
## 1 = walkable by bots (open, minus nav-blocking props).
var nav_cells: PackedByteArray = PackedByteArray()
## Generated walls plus the authored props: everything that gets a mesh.
var solids: Array[MapProp] = []
var generated_wall_count: int = 0

static func compile(map: MapDefinition) -> CompiledMap:
	var compiled := CompiledMap.new()
	compiled.definition = map
	compiled.cell_size = map.cell_size

	# --- bounds ------------------------------------------------------------
	var min_x := INF
	var min_z := INF
	var max_x := -INF
	var max_z := -INF
	for area in map.areas:
		min_x = minf(min_x, area.rect.position.x)
		min_z = minf(min_z, area.rect.position.y)
		max_x = maxf(max_x, area.rect.end.x)
		max_z = maxf(max_z, area.rect.end.y)
	min_x -= map.padding
	min_z -= map.padding
	max_x += map.padding
	max_z += map.padding
	compiled.origin = Vector2(min_x, min_z)
	compiled.bounds = AABB(Vector3(min_x, 0.0, min_z), Vector3(max_x - min_x, 20.0, max_z - min_z))
	compiled.cols = int(ceil((max_x - min_x) / compiled.cell_size))
	compiled.rows = int(ceil((max_z - min_z) / compiled.cell_size))

	# --- rasterise the walkable areas --------------------------------------
	var count := compiled.cols * compiled.rows
	compiled.open_cells = PackedByteArray()
	compiled.open_cells.resize(count)
	for area in map.areas:
		var cx0 := maxi(0, int(floor((area.rect.position.x - min_x) / compiled.cell_size)))
		var cx1 := mini(compiled.cols - 1, int(ceil((area.rect.end.x - min_x) / compiled.cell_size)) - 1)
		var cz0 := maxi(0, int(floor((area.rect.position.y - min_z) / compiled.cell_size)))
		var cz1 := mini(compiled.rows - 1, int(ceil((area.rect.end.y - min_z) / compiled.cell_size)) - 1)
		for cz in range(cz0, cz1 + 1):
			for cx in range(cx0, cx1 + 1):
				compiled.open_cells[cz * compiled.cols + cx] = 1

	compiled._generate_walls(map)
	compiled.solids.append_array(map.props)
	compiled._build_nav_cells(map)
	return compiled

## Merges the closed cells into as few boxes as the renderer can get away with.
func _generate_walls(map: MapDefinition) -> void:
	var consumed := PackedByteArray()
	consumed.resize(cols * rows)
	var index := 0
	for cz in rows:
		for cx in cols:
			var here := cz * cols + cx
			if open_cells[here] == 1 or consumed[here] == 1:
				continue
			# Grow east, then south for as long as the full width stays closed.
			var width := 1
			while cx + width < cols and open_cells[cz * cols + cx + width] == 0 and consumed[cz * cols + cx + width] == 0:
				width += 1
			var height := 1
			var growing := true
			while growing and cz + height < rows:
				for k in width:
					var probe := (cz + height) * cols + cx + k
					if open_cells[probe] == 1 or consumed[probe] == 1:
						growing = false
						break
				if growing:
					height += 1
			for dz in height:
				for dx in width:
					consumed[(cz + dz) * cols + cx + dx] = 1

			var size_x := width * cell_size
			var size_z := height * cell_size
			var wall := MapProp.new()
			wall.id = StringName("wall_%d" % index)
			wall.kind = GameEnums.PropKind.WALL
			wall.shape = MapProp.Shape.BOX
			wall.size = Vector3(size_x, map.wall_height, size_z)
			wall.position = Vector3(
				origin.x + cx * cell_size + size_x * 0.5,
				map.wall_height * 0.5,
				origin.y + cz * cell_size + size_z * 0.5)
			wall.color = map.wall_color
			wall.blocks_nav = true
			solids.append(wall)
			index += 1
	generated_wall_count = index

func _build_nav_cells(map: MapDefinition) -> void:
	nav_cells = open_cells.duplicate()
	for prop in map.props:
		if not prop.blocks_nav or not prop.collidable:
			continue
		var half := Vector2(prop.size.x, prop.size.z) * 0.5
		var cx0 := maxi(0, int(floor((prop.position.x - half.x - origin.x) / cell_size)))
		var cx1 := mini(cols - 1, int(floor((prop.position.x + half.x - origin.x) / cell_size)))
		var cz0 := maxi(0, int(floor((prop.position.z - half.y - origin.y) / cell_size)))
		var cz1 := mini(rows - 1, int(floor((prop.position.z + half.y - origin.y) / cell_size)))
		for cz in range(cz0, cz1 + 1):
			for cx in range(cx0, cx1 + 1):
				nav_cells[cz * cols + cx] = 0

	# A platform is floor at another height. Close the cells its edge runs through, which
	# leaves the ramp as the way up.
	for prop in map.props:
		if prop.kind != GameEnums.PropKind.PLATFORM and prop.kind != GameEnums.PropKind.RAMP:
			continue
		var low := to_cell(prop.position - prop.size * 0.5) - Vector2i.ONE
		var high := to_cell(prop.position + prop.size * 0.5) + Vector2i.ONE
		for cz in range(maxi(0, low.y), mini(rows - 1, high.y) + 1):
			for cx in range(maxi(0, low.x), mini(cols - 1, high.x) + 1):
				if nav_cells[cz * cols + cx] == 1 and _has_ledge(map, cx, cz):
					nav_cells[cz * cols + cx] = 0

## Samples slightly beyond the cell, so an edge lying exactly on its border counts too.
func _has_ledge(map: MapDefinition, cx: int, cz: int) -> bool:
	const STEP := 0.25
	var count := int(cell_size / STEP) + 2
	var corner := Vector2(origin.x + cx * cell_size, origin.y + cz * cell_size) - Vector2.ONE * STEP * 0.5
	var above := PackedFloat32Array()
	above.resize(count)
	for j in count:
		var left := 0.0
		for i in count:
			var here := _floor_height(map, corner.x + i * STEP, corner.y + j * STEP)
			if (i > 0 and absf(here - left) > LEDGE_HEIGHT) or (j > 0 and absf(here - above[i]) > LEDGE_HEIGHT):
				return true
			left = here
			above[i] = here
	return false

## Height of the ground, platform or ramp at a point.
func _floor_height(map: MapDefinition, x: float, z: float) -> float:
	const RAMP_REACH := 0.75  # ramps stop just short of the platform they lead to
	var best := 0.0
	for prop in map.props:
		var from_centre := Vector2(x - prop.position.x, z - prop.position.z)
		if prop.kind == GameEnums.PropKind.PLATFORM:
			if absf(from_centre.x) <= prop.size.x * 0.5 and absf(from_centre.y) <= prop.size.z * 0.5:
				best = maxf(best, prop.position.y + prop.size.y * 0.5)
		elif prop.kind == GameEnums.PropKind.RAMP:
			var tilt := prop.rotation_degrees_axis
			var climbs_z := tilt.x != 0.0
			var angle := deg_to_rad(absf(tilt.x) + absf(tilt.z))
			var slope := prop.size.z if climbs_z else prop.size.x
			var width := prop.size.x if climbs_z else prop.size.z
			var length := slope * cos(angle)
			var along := -from_centre.y * signf(tilt.x) if climbs_z else from_centre.x * signf(tilt.z)
			var across := from_centre.x if climbs_z else from_centre.y
			if absf(across) <= width * 0.5 and along >= -length * 0.5 and along <= length * 0.5 + RAMP_REACH:
				best = maxf(best, slope * sin(angle) * clampf(along / length + 0.5, 0.0, 1.0))
	return best

# ------------------------------------------------------------------ queries --
func is_nav_open(cx: int, cz: int) -> bool:
	if cx < 0 or cz < 0 or cx >= cols or cz >= rows:
		return false
	return nav_cells[cz * cols + cx] == 1

func to_cell(position: Vector3) -> Vector2i:
	return Vector2i(
		int(floor((position.x - origin.x) / cell_size)),
		int(floor((position.z - origin.y) / cell_size)))

func to_world(cx: int, cz: int) -> Vector3:
	return Vector3(origin.x + (cx + 0.5) * cell_size, 0.0, origin.y + (cz + 0.5) * cell_size)

func is_navigable(position: Vector3) -> bool:
	var cell := to_cell(position)
	return is_nav_open(cell.x, cell.y)

## Nearest navigable position, searched in rings. Used to sanitise bot goals.
func nearest_navigable(position: Vector3, max_radius: int = 12) -> Vector3:
	var cell := to_cell(position)
	if is_nav_open(cell.x, cell.y):
		return to_world(cell.x, cell.y)
	for r in range(1, max_radius + 1):
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				if maxi(absi(dx), absi(dz)) != r:
					continue
				if is_nav_open(cell.x + dx, cell.y + dz):
					return to_world(cell.x + dx, cell.y + dz)
	return position

func navigable_cell_count() -> int:
	var total := 0
	for value in nav_cells:
		total += value
	return total

## Builds a flat NavigationMesh from the walkable cells, pulled back from every wall by
## `clearance` so that a path never asks a body to be where only its centre would fit.
##
## A cell surrounded by open cells is one polygon. A cell that touches a wall is cut into a
## 3 x 3 grid, and the strips along the wall are left out. Neighbours always share their
## vertices, which is what connects polygons to each other.
func build_navigation_mesh(clearance: float = NAV_CLEARANCE) -> NavigationMesh:
	var nav := NavigationMesh.new()
	nav.agent_radius = clearance
	nav.agent_height = 2.0
	# cell_size stays at the engine default so it matches the navigation map's.
	var margin := minf(clearance, cell_size * 0.45)
	var offsets: Array[float] = [0.0, margin, cell_size - margin]
	var vertices := PackedVector3Array()
	var lookup := {}

	# Grid lines are numbered three to a cell: its edge, then the two cuts inside it.
	var vertex := func(line_x: int, line_z: int) -> int:
		var key := Vector2i(line_x, line_z)
		if not lookup.has(key):
			lookup[key] = vertices.size()
			vertices.append(Vector3(
				origin.x + (line_x / 3) * cell_size + offsets[line_x % 3], 0.02,
				origin.y + (line_z / 3) * cell_size + offsets[line_z % 3]))
		return lookup[key]

	var polygons: Array[PackedInt32Array] = []
	for cz in rows:
		for cx in cols:
			if not is_nav_open(cx, cz):
				continue
			var x := cx * 3
			var z := cz * 3
			if _is_nav_interior(cx, cz):
				# Walk the outline, stopping at the cuts wherever the neighbour has them.
				var outline := PackedInt32Array()
				for side in [
						[Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, -1)], [Vector2i(3, 0), Vector2i(0, 1), Vector2i(1, 0)],
						[Vector2i(3, 3), Vector2i(-1, 0), Vector2i(0, 1)], [Vector2i(0, 3), Vector2i(0, -1), Vector2i(-1, 0)]]:
					var start: Vector2i = side[0]
					var step: Vector2i = side[1]
					var beyond: Vector2i = side[2]
					var stops := 1 if _is_nav_interior(cx + beyond.x, cz + beyond.y) else 3
					for i in stops:
						outline.append(vertex.call(x + start.x + step.x * i, z + start.y + step.y * i))
				polygons.append(outline)
				continue
			for tz in 3:
				for tx in 3:
					var dx := tx - 1
					var dz := tz - 1
					if is_nav_open(cx + dx, cz) and is_nav_open(cx, cz + dz) and is_nav_open(cx + dx, cz + dz):
						polygons.append(PackedInt32Array([
							vertex.call(x + tx, z + tz), vertex.call(x + tx + 1, z + tz),
							vertex.call(x + tx + 1, z + tz + 1), vertex.call(x + tx, z + tz + 1)]))
	nav.vertices = vertices
	for polygon in polygons:
		nav.add_polygon(polygon)
	return nav

func _is_nav_interior(cx: int, cz: int) -> bool:
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			if not is_nav_open(cx + dx, cz + dz):
				return false
	return true
