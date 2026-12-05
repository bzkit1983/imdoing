extends RefCounted

const MAP := Rect2(0, 0, 640, 320)
const CROSSING := Vector2(245, 102)
const ROUTE := [Vector2(42, 298), Vector2(42, 46), Vector2(245, 46),
	Vector2(245, 180), Vector2(363, 180), Vector2(363, 102),
	Vector2(137, 102), Vector2(137, 255), Vector2(558, 255),
	Vector2(558, 184), Vector2(492, 184), Vector2(492, 52), Vector2(610, 52)]
const SHELVES := [Rect2(72, 166, 35, 22), Rect2(539, 109, 63, 22)]
const TERMINALS := [Rect2(22, 280, 40, 38), Rect2(594, 31, 42, 42)]
# 0 = customer, 1 = thief, 2 = fast thief, 3 = troublemaker.
const WAVES := [
	[[0.0, 1], [0.8, 1], [1.6, 1], [8.0, 0], [12.0, 1], [12.8, 1],
		[19.0, 0], [25.0, 1], [25.8, 1]],
	[[0.0, 1], [0.7, 1], [1.4, 1], [5.0, 0], [10.0, 1], [10.8, 1],
		[15.0, 0], [21.0, 1], [21.7, 1], [22.4, 1], [26.0, 0]],
	[[0.0, 1], [0.7, 1], [1.4, 1], [6.0, 0], [10.0, 1], [10.7, 1],
		[11.4, 1], [17.0, 0], [23.0, 1], [23.7, 1], [24.4, 1], [28.0, 0]],
]
const SECOND_WAVES := [
	[[0.0, 1], [1.0, 1], [4.0, 3], [5.0, 0], [6.0, 1], [7.4, 2],
		[7.7, 2], [10.0, 1], [10.5, 2], [10.8, 2], [14.0, 0], [17.0, 1]],
	[[0.0, 1], [1.0, 3], [2.0, 0], [3.5, 2], [3.8, 2], [4.1, 2], [5.0, 1],
		[7.0, 2], [7.3, 2], [9.0, 1], [10.0, 3], [11.0, 0], [12.0, 1],
		[13.0, 2], [13.3, 2], [17.0, 1]],
	[[0.0, 1], [0.5, 1], [1.0, 3], [2.0, 0], [3.5, 2], [3.8, 2], [4.1, 2],
		[5.0, 1], [6.8, 2], [7.1, 2], [8.0, 1], [9.0, 3], [10.0, 0],
		[11.0, 1], [11.5, 2], [11.8, 2], [12.1, 2], [14.0, 1], [17.0, 1]],
]
const THIRD_WAVES := [
	[[0.0, 1], [0.5, 1], [1.0, 3], [3.0, 2], [3.18, 2], [3.6, 2], [3.78, 2], [4.2, 2], [4.38, 2],
		[8.0, 0], [9.0, 1], [9.5, 1], [11.0, 2], [11.18, 2], [11.5, 2], [11.68, 2], [12.0, 2], [12.18, 2],
		[16.0, 3], [18.0, 1], [18.5, 1], [19.0, 2], [19.18, 2], [25.0, 1]],
	[[0.0, 2], [0.18, 2], [0.4, 2], [0.58, 2], [0.8, 2], [0.98, 2], [3.0, 3], [4.0, 1], [4.5, 1],
		[5.0, 1], [8.0, 2], [8.18, 2], [8.4, 2], [8.58, 2], [8.8, 2], [8.98, 2], [11.0, 0], [12.0, 3],
		[14.0, 1], [14.5, 1], [16.0, 2], [16.18, 2], [16.4, 2], [16.58, 2], [16.8, 2], [16.98, 2], [17.2, 2], [17.38, 2],
		[18.1, 2], [18.28, 2], [18.6, 2], [18.78, 2], [22.0, 1], [22.5, 1], [25.0, 3], [27.0, 2], [27.18, 2], [27.4, 2], [27.58, 2]],
	[[0.0, 3], [0.6, 1], [1.0, 1], [1.5, 1], [3.0, 2], [3.18, 2], [3.4, 2], [3.58, 2], [3.8, 2], [3.98, 2],
		[5.0, 2], [5.18, 2], [7.0, 3], [8.0, 1], [8.5, 1], [9.0, 0], [11.0, 2], [11.18, 2], [11.4, 2], [11.58, 2],
		[11.8, 2], [11.98, 2], [12.2, 2], [12.38, 2], [15.0, 3], [16.0, 1], [16.5, 1], [18.0, 2], [18.18, 2],
		[18.4, 2], [18.58, 2], [18.8, 2], [18.98, 2], [19.2, 2], [19.38, 2], [23.0, 3], [24.0, 1], [24.5, 1],
		[26.0, 2], [26.18, 2], [26.4, 2], [26.58, 2], [26.8, 2], [26.98, 2]],
]
const STAGES := [WAVES, SECOND_WAVES, THIRD_WAVES]
const WARMUP_SPEED_MULTIPLIER := 0.8
const THIEF_SPEED_MULTIPLIER := 1.3
const ROAD_HALF := 15.0
const BASE := 10.0
const SHOT_RANGE := 54.375
const BOTTLE_RANGE := 92.0
const BOTTLE_INTERVAL := 0.8
const BOTTLE_SPEED := 260.0
const ICE_RANGE := 74.0
const ICE_INTERVAL := 1.5
const ICE_DAMAGE := 0.5
const ICE_SLOW_TIME := 5.0
const ICE_SPEED_MULTIPLIER := 0.65
const BLAST := 30.0
const FLIGHT := 0.4
const INTERVAL := 2.8
const START_CASH := 100
const BOUNTIES := [1, 6, 8, 8]
const COST := 100
const BOTTLE_COST := 40
const ICE_COST := 60
const START_LIVES := 4

enum Cannon { CAN, BOTTLE, ICE }

class Walker:
	var bounty: int
	var thief: bool
	var troublemaker: bool
	var fast_thief: bool
	var slow_remaining := 0.0
	var speed: float
	var max_hp: int
	var hp: float
	var distance := 0.0
	var point: Vector2 = ROUTE[0]

	func _init(kind: int) -> void:
		bounty = BOUNTIES[kind]
		thief = kind == 1 or kind == 2
		troublemaker = kind == 3
		fast_thief = kind == 2
		speed = [30.0, 34.5, 45.0, 20.0][kind]
		max_hp = [3, 5, 3, 20][kind]
		hp = max_hp

class Tower:
	var point: Vector2
	var cooldown := 0.0
	var kind: Cannon

	func _init(position: Vector2, cannon: Cannon = Cannon.CAN) -> void:
		point = position
		kind = cannon

class Shot:
	var origin: Vector2
	var target: Vector2
	var age := 0.0
	var tracked: Walker
	var point: Vector2
	var kind: Cannon

	func _init(from: Vector2, to: Vector2, lock_on: Walker = null, cannon: Cannon = Cannon.CAN) -> void:
		kind = cannon
		origin = from
		target = to
		tracked = lock_on
		point = from

enum Phase { PREP, WAVE, RESULT }

var phase := Phase.PREP
var level := 1
var wave := 0
var lives := START_LIVES
var cash := 0
var wave_time := 0.0
var won := false
var walkers: Array[Walker] = []
var towers: Array[Tower] = []
var shots: Array[Shot] = []
var flashes: Array[Vector2] = []
var dual_hits: Array[Vector2] = []
var _opening: Array[Tower] = []
var _opening_cash := START_CASH
var _opening_lives := START_LIVES
var _spawn_index := 0
var _path := Curve2D.new()


func _init() -> void:
	for point: Vector2 in ROUTE:
		_path.add_point(point)
	retry()


func next_level() -> void:
	if phase != Phase.RESULT or not won or level >= STAGES.size():
		return
	level += 1
	_capture_opening()
	retry()


func _capture_opening() -> void:
	_opening_cash = cash
	_opening_lives = lives
	_opening.clear()
	for tower in towers:
		_opening.append(Tower.new(tower.point, tower.kind))


func retry() -> void:
	lives = _opening_lives
	cash = _opening_cash
	wave = 0
	wave_time = 0.0
	won = false
	phase = Phase.PREP
	walkers.clear()
	shots.clear()
	flashes.clear()
	dual_hits.clear()
	towers.clear()
	for tower in _opening:
		towers.append(Tower.new(tower.point, tower.kind))


func start_wave() -> void:
	if phase != Phase.PREP or towers.is_empty():
		return
	if wave == 0:
		_capture_opening()
	for tower in towers:
		tower.cooldown = 0.0
	wave_time = 0.0
	_spawn_index = 0
	phase = Phase.WAVE


func can_place(point: Vector2, ignored: Tower = null) -> bool:
	if not MAP.grow(-BASE).has_point(point):
		return false
	if point.distance_to(_path.get_closest_point(point)) < ROAD_HALF + BASE:
		return false
	for shelf: Rect2 in SHELVES + TERMINALS:
		if point.distance_to(point.clamp(shelf.position, shelf.end)) < BASE:
			return false
	for tower in towers:
		if tower != ignored and point.distance_to(tower.point) < BASE * 2.0:
			return false
	return true


static func cannon_cost(kind: Cannon) -> int:
	return [COST, BOTTLE_COST, ICE_COST][kind]


static func cannon_range(kind: Cannon) -> float:
	return [SHOT_RANGE, BOTTLE_RANGE, ICE_RANGE][kind]


func can_buy(kind: Cannon) -> bool:
	return phase != Phase.RESULT and cash >= cannon_cost(kind)


func place(point: Vector2, moving: Tower = null, kind: Cannon = Cannon.CAN) -> bool:
	if phase == Phase.RESULT or not can_place(point, moving):
		return false
	if moving != null:
		if phase != Phase.PREP or not towers.has(moving):
			return false
		moving.point = point
	else:
		if not can_buy(kind):
			return false
		cash -= cannon_cost(kind)
		towers.append(Tower.new(point, kind))
	return true


func tick(delta: float) -> void:
	flashes.clear()
	dual_hits.clear()
	if phase != Phase.WAVE:
		return
	wave_time += delta
	var stage_waves: Array = STAGES[level - 1]
	var population: Array = stage_waves[wave]
	var speed_multiplier: float = [WARMUP_SPEED_MULTIPLIER, 1.0, 1.85][level - 1]
	while _spawn_index < population.size() and wave_time >= float(population[_spawn_index][0]):
		var kind := int(population[_spawn_index][1])
		var arriving := Walker.new(kind)
		if level == 3 and kind == 2:
			arriving.max_hp = 8
			arriving.hp = arriving.max_hp
		walkers.append(arriving)
		_spawn_index += 1
	for i in range(walkers.size() - 1, -1, -1):
		var walker := walkers[i]
		var slowed_time := minf(delta, walker.slow_remaining)
		walker.slow_remaining = maxf(0.0, walker.slow_remaining - delta)
		var base_speed := walker.speed * (THIEF_SPEED_MULTIPLIER if walker.thief else 1.0)
		walker.distance += base_speed * speed_multiplier * (delta - slowed_time * (1.0 - ICE_SPEED_MULTIPLIER))
		if walker.distance >= _path.get_baked_length():
			walkers.remove_at(i)
			if walker.thief:
				lives -= 1
				if lives == 0:
					_finish(false)
					return
		else:
			walker.point = _path.sample_baked(walker.distance)
	for i in range(shots.size() - 1, -1, -1):
		var shot := shots[i]
		if shot.tracked != null:
			if not walkers.has(shot.tracked):
				shots.remove_at(i)
				continue
			shot.point = shot.point.move_toward(shot.tracked.point, BOTTLE_SPEED * delta)
			if shot.point.is_equal_approx(shot.tracked.point):
				var ice := shot.kind == Cannon.ICE
				if ice:
					shot.tracked.slow_remaining = ICE_SLOW_TIME
				_damage(walkers.find(shot.tracked), ICE_DAMAGE if ice else 1.0)
				shots.remove_at(i)
			continue
		shot.age += delta
		if shot.age >= FLIGHT:
			_impact(shot.target)
			shots.remove_at(i)
	for tower in towers:
		tower.cooldown = maxf(0.0, tower.cooldown - delta)
		if tower.cooldown > 0.0:
			continue
		if tower.kind != Cannon.CAN:
			var tracked := _pick_bottle_target(tower.point, tower.kind)
			if tracked != null:
				shots.append(Shot.new(tower.point, tracked.point, tracked, tower.kind))
				tower.cooldown = ICE_INTERVAL if tower.kind == Cannon.ICE else BOTTLE_INTERVAL
		else:
			var target := _pick_target(tower.point)
			if target.is_finite():
				shots.append(Shot.new(tower.point, target))
				tower.cooldown = INTERVAL
	if _spawn_index == population.size() and walkers.is_empty():
		shots.clear()
		if wave == stage_waves.size() - 1:
			_finish(true)
		else:
			wave += 1
			phase = Phase.PREP


func _finish(success: bool) -> void:
	won = success
	phase = Phase.RESULT
	shots.clear()


func _impact(target: Vector2) -> void:
	flashes.append(target)
	var thief_hit := false
	var guest_hit := false
	for i in range(walkers.size() - 1, -1, -1):
		var walker := walkers[i]
		if walker.point.distance_squared_to(target) > BLAST * BLAST + 0.01:
			continue
		thief_hit = thief_hit or walker.thief
		guest_hit = guest_hit or not walker.thief
		_damage(i, 2)
	if thief_hit and guest_hit:
		dual_hits.append(target)


func _damage(index: int, amount: float) -> void:
	var walker := walkers[index]
	walker.hp -= amount
	if walker.hp > 0:
		return
	cash += walker.bounty

	walkers.remove_at(index)


func _pick_bottle_target(origin: Vector2, kind: Cannon = Cannon.BOTTLE) -> Walker:
	var best: Walker = null
	var best_priority := -1
	var radius := cannon_range(kind)
	for walker in walkers:
		if origin.distance_squared_to(walker.point) > radius * radius:
			continue
		var priority := 0
		if walker.troublemaker:
			priority = 2
		elif kind == Cannon.ICE and walker.fast_thief and walker.slow_remaining <= 0.0:
			priority = 1
		if priority > best_priority or (priority == best_priority and walker.distance > best.distance):
			best = walker
			best_priority = priority
	return best


func _pick_target(origin: Vector2) -> Vector2:
	var candidates: Array[Vector2] = []
	var nearby: Array[Walker] = []
	for walker in walkers:
		var distance := origin.distance_to(walker.point)
		if distance <= SHOT_RANGE + BLAST:
			nearby.append(walker)
			candidates.append(origin.move_toward(walker.point, SHOT_RANGE))
			_circle_crossings(candidates, origin, SHOT_RANGE, walker.point, BLAST)
	for i in range(nearby.size()):
		for j in range(i):
			var first := nearby[i].point
			var second := nearby[j].point
			candidates.append((first + second) * 0.5)
			_circle_crossings(candidates, first, BLAST, second, BLAST)
	var best := Vector2.INF
	var best_count := 0
	var best_decoys := 0
	var best_thieves := 0
	var best_distance := INF
	for point in candidates:
		if point.distance_squared_to(origin) > SHOT_RANGE * SHOT_RANGE + 0.01:
			continue
		var count := 0
		var thieves := 0
		var spread := 0.0
		var decoys := 0
		for walker in nearby:
			var distance := point.distance_squared_to(walker.point)
			if distance <= BLAST * BLAST + 0.01:
				count += 1
				thieves += int(walker.thief)
				decoys += int(walker.troublemaker)
				spread += distance
		if decoys > best_decoys or (decoys == best_decoys and (
			count > best_count or (count == best_count and count > 0
			and (thieves > best_thieves or (thieves == best_thieves and spread < best_distance)))
		)):
			best_decoys = decoys
			best = point
			best_count = count
			best_thieves = thieves
			best_distance = spread
	return best


static func _circle_crossings(points: Array[Vector2], a: Vector2, ar: float, b: Vector2, br: float) -> void:
	var separation := a.distance_to(b)
	if is_zero_approx(separation) or separation > ar + br or separation < absf(ar - br):
		return
	var along := (ar * ar - br * br + separation * separation) / (2.0 * separation)
	var axis := (b - a) / separation
	var middle := a + axis * along
	var offset := axis.orthogonal() * sqrt(maxf(0.0, ar * ar - along * along))
	points.append(middle + offset)
	points.append(middle - offset)
