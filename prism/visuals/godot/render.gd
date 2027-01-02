extends SceneTree
var pool: Array[MeshInstance3D] = []
var camera: Camera3D
var floor_mesh: MeshInstance3D
var env: Environment
var colors: Array[StandardMaterial3D] = []

func _initialize() -> void:
	call_deferred("produce")

func vec(a: Array, i: int) -> Vector3:
	return Vector3(a[i], a[i+1], a[i+2])

func rgb(a: Array, i: int) -> Color:
	return Color(a[i]/255.0,a[i+1]/255.0,a[i+2]/255.0)

func produce() -> void:
	var args = OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Expected scene JSON and output directory")
		quit(2)
		return
	var frames = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not frames is Array or frames.is_empty():
		quit(2)
		return
	var world = Node3D.new()
	root.add_child(world)
	camera = Camera3D.new()
	world.add_child(camera)
	camera.current = true
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.87,0.92,1.0)
	env.ambient_light_energy = 0.52
	var we = WorldEnvironment.new()
	we.environment = env
	world.add_child(we)
	var sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48,-40,0)
	sun.light_energy = 0.86
	sun.shadow_enabled = true
	world.add_child(sun)
	var rim = DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-30,135,0)
	rim.light_color = Color(1.0,0.90,0.7)
	rim.light_energy = 0.30
	world.add_child(rim)
	floor_mesh = MeshInstance3D.new()
	var plane = PlaneMesh.new()
	plane.size=Vector2(500,500)
	floor_mesh.mesh=plane
	floor_mesh.position.y=-0.015
	var fm = StandardMaterial3D.new()
	fm.roughness=0.95
	floor_mesh.material_override=fm
	world.add_child(floor_mesh)
	var cube = BoxMesh.new()
	cube.size=Vector3.ONE
	for i in range(512):
		var node = MeshInstance3D.new()
		var material=StandardMaterial3D.new()
		material.roughness=0.68
		node.mesh=cube
		node.material_override=material
		node.visible=false
		world.add_child(node)
		pool.append(node)
		colors.append(material)
	for f in frames.size():
		var c: Array = frames[f][0]
		var boxes: Array=frames[f][1]
		env.background_color=rgb(c,10)
		fm.albedo_color=rgb(c,13)
		camera.position=vec(c,0)
		camera.look_at(vec(c,3), Vector3.UP)
		var near = 0.05
		var size = 1920.0*near/float(c[6])
		# Match the original optical centre (504,730) on a 1080x1920 canvas.
		camera.set_frustum(size,Vector2(36.0,-230.0)*near/float(c[6]),near,10000.0)
		for i in range(pool.size()):
			var node=pool[i]
			node.visible=i<boxes.size()
			if node.visible:
				var b: Array=boxes[i]
				node.position=vec(b,0)
				node.rotation_order=EULER_ORDER_ZYX
				node.rotation=vec(b,6)
				node.scale=vec(b,3)
				colors[i].albedo_color=rgb(b,9)
		await process_frame
		await RenderingServer.frame_post_draw
		var image = root.get_texture().get_image()
		if image == null or image.is_empty():
			push_error("Actual GPU/OpenGL image unavailable")
			quit(3)
			return
		var status=image.save_jpg(args[1].path_join("%06d.jpg" % f),0.93)
		if status != OK:
			quit(4)
			return
		if f%150==0:
			print("Godot frames ", f, "/",frames.size())
	quit(0)
