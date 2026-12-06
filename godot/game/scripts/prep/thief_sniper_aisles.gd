extends RefCounted

const COLUMNS := [-7.0, 0.0, 7.0]
const ROWS := [-3.25, -5.9, -8.25, -12.5, -14.7]

var _paths := AStar3D.new()


func _init() -> void:
	for row in ROWS.size():
		for column in COLUMNS.size():
			var id := row * COLUMNS.size() + column
			_paths.add_point(id, Vector3(COLUMNS[column], 0, ROWS[row]))
			if column > 0:
				_paths.connect_points(id - 1, id)
			if row > 0:
				_paths.connect_points(id - COLUMNS.size(), id)


func waypoint(id: int) -> Vector3:
	return _paths.get_point_position(id)


func pick_route(from: Vector3, rng: RandomNumberGenerator) -> PackedVector3Array:
	var start := _paths.get_closest_point(from)
	var destination := posmod(start + rng.randi_range(1, _paths.get_point_count() - 1),
		_paths.get_point_count())
	return _route_from(from, start, destination)


func route_to(from: Vector3, destination: int) -> PackedVector3Array:
	return _route_from(from, _paths.get_closest_point(from), destination)


func _route_from(from: Vector3, start: int, destination: int) -> PackedVector3Array:
	var route := _paths.get_point_path(start, destination)
	if from.is_equal_approx(route[0]):
		route.remove_at(0)
	return route
