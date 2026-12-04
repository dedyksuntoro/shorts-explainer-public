#!/usr/bin/env python3
"""
Blender 4.2 LTS Procedural 3D X-Ray Product Anatomy Generator — "SSD vs HDD" (v2 Polished)
Produces crisp, high-contrast neutral studio PBR mechanical X-Ray animations:
  - Detailed 3.5" HDD: machined gunmetal chassis, recessed bay, stacked mirror-chrome
    magnetic platters spinning continuously, copper spindle core, stainless Torx bolts,
    pivoting voice-coil actuator arm sweeping cleanly across outer-to-mid data tracks,
    vivid head-crash danger ring, SATA pins, & animated translucent frosted X-Ray lid.
  - Detailed 2.5" SSD: slim anodized charcoal housing, translucent X-Ray top cover,
    deep emerald PCB, brushed-titanium Controller IC, 4x 3D TLC NAND Flash chips, DRAM cache,
    gold SMD capacitors, central-corridor copper bus traces (zero chip clipping!), &
    animated glowing cyan/gold electronic data pulses.
  - Rich midtone studio cyclorama + directional 3-point softbox lighting + AgX Punchy + DOF.
"""
import argparse
import math
import os
import sys
import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["preview", "render"], default="preview")
    ap.add_argument(
        "--shot",
        choices=["shot1_duo", "shot2_hdd_xray", "shot3_ssd_xray", "shot4_dual_xray", "all"],
        default="all",
    )
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--samples", type=int, default=6)
    ap.add_argument("--res-scale", type=int, default=75, help="Percentage of 1080x1920 (75 = 810x1440 crisp HD)")
    return ap.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, base_color, metallic=0.0, roughness=0.4, alpha=1.0, emission=None, emission_strength=0.0, ior=1.45):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.999 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def make_xray_shell_mat(name, base_color=(0.76, 0.80, 0.86), alpha=0.22):
    """Crisp Editorial-style translucent frosted X-Ray shell with luminous Fresnel silhouette rim."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    val_mult = nt.nodes.new("ShaderNodeMath")
    val_mult.operation = "MULTIPLY"
    val_mult.name = "XRayAlphaScale"
    val_mult.inputs[1].default_value = 1.0

    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85

    lw.inputs["Blend"].default_value = 0.30
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (alpha, alpha, alpha, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    rim_a = min(1.0, alpha * 2.6 + 0.24)
    ramp.color_ramp.elements[1].color = (rim_a, rim_a, rim_a, 1.0)

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], val_mult.inputs[0])
    nt.links.new(val_mult.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def add_box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.025, mat=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, radius, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=64, bevel=0.008, mat=None, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def setup_studio(scene, samples=6, res_scale=75):
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = False
    scene.eevee.use_shadows = True
    scene.eevee.shadow_resolution_scale = 1.0
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_scale
    scene.render.fps = 24
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92

    # Crisp AgX studio color management with true contrast so metals gleam & white data cards POP!
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = -0.18

    # Rich mid-tone neutral studio environment seamlessly matched to infinite cyclorama
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.37, 0.37, 0.36, 1.0)
    bg.inputs["Strength"].default_value = 0.62

    # Infinite matte warm-gray studio cyclorama floor (no visible horizon seam!)
    floor_mat = make_mat("StudioFloor", (0.38, 0.38, 0.37), metallic=0.0, roughness=0.82)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0, 0, 0.0))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(floor_mat)

    # Subtle crisp studio grid lines
    line_mat = make_mat("GridLine", (0.28, 0.29, 0.30), roughness=0.88)
    for k in range(-5, 6):
        add_box(f"GridX_{k}", (18.0, 0.014, 0.002), loc=(0, k * 1.5, 0.001), bevel=0, mat=line_mat)
        add_box(f"GridY_{k}", (0.014, 18.0, 0.002), loc=(k * 1.5, 0, 0.001), bevel=0, mat=line_mat)

    # Directional High-Contrast 3-Point Softbox Studio Rig
    def add_area(name, loc, rot_deg, energy, size, color):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.active_object
        l.name = name
        l.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        l.data.energy = energy
        l.data.size = size
        l.data.color = color
        return l

    add_area("KeyLight",  (-4.8, -4.8, 6.8), (44, 0, -42), 1450, 3.8, (1.00, 0.97, 0.92))
    add_area("FillLight", (6.2, -3.2, 4.4),  (58, 0,  58),  420, 5.2, (0.86, 0.93, 1.00))
    add_area("RimLight",  (0.4,  6.2, 5.0),  (-52, 0, 176), 950, 4.6, (1.00, 0.99, 0.95))


def build_hdd(parent_loc=(-1.22, 0.0, 0.0)):
    """Detailed 3.5-inch Mechanical HDD with mirror platter, track-aligned actuator arm & X-Ray lid."""
    root = bpy.data.objects.new("HDD_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = parent_loc

    # Rich PBR Materials
    m_chassis = make_mat("HDD_Chassis", (0.10, 0.11, 0.13), metallic=0.72, roughness=0.34)
    m_bay = make_mat("HDD_Bay", (0.04, 0.045, 0.055), metallic=0.25, roughness=0.58)
    m_platter = make_mat("HDD_PlatterChrome", (0.86, 0.89, 0.94), metallic=0.98, roughness=0.10)
    m_track_accent = make_mat("HDD_TrackAccent", (0.06, 0.62, 0.95), metallic=0.5, roughness=0.20, emission=(0.08, 0.72, 1.0), emission_strength=0.9)
    m_spindle = make_mat("HDD_SpindleSteel", (0.68, 0.71, 0.76), metallic=0.94, roughness=0.20)
    m_copper = make_mat("HDD_CopperCoil", (0.86, 0.40, 0.12), metallic=0.92, roughness=0.22)
    m_arm = make_mat("HDD_ActuatorArm", (0.84, 0.86, 0.90), metallic=0.90, roughness=0.18)
    m_magnet = make_mat("HDD_Magnet", (0.24, 0.26, 0.30), metallic=0.84, roughness=0.30)
    m_gold = make_mat("SATA_Gold", (0.96, 0.74, 0.18), metallic=0.95, roughness=0.18)
    m_black = make_mat("Plastic_Black", (0.03, 0.03, 0.04), metallic=0.0, roughness=0.55)
    m_crash_glow = make_mat(
        "HDD_CrashGlow", (1.0, 0.10, 0.08), roughness=0.15, alpha=0.001,
        emission=(1.0, 0.12, 0.08), emission_strength=12.0
    )
    m_lid_xray = make_xray_shell_mat("HDD_Lid_XRay", base_color=(0.78, 0.82, 0.88), alpha=0.15)

    # Outer Machined Aluminum Body
    add_box("HDD_Base", (2.10, 2.94, 0.24), loc=(0, 0, 0.12), bevel=0.04, mat=m_chassis, parent=root)
    add_box("HDD_WallL", (0.14, 2.94, 0.32), loc=(-0.98, 0, 0.34), bevel=0.02, mat=m_chassis, parent=root)
    add_box("HDD_WallR", (0.14, 2.94, 0.32), loc=(0.98, 0, 0.34), bevel=0.02, mat=m_chassis, parent=root)
    add_box("HDD_WallT", (2.10, 0.16, 0.32), loc=(0, 1.39, 0.34), bevel=0.02, mat=m_chassis, parent=root)
    add_box("HDD_WallB", (2.10, 0.16, 0.32), loc=(0, -1.39, 0.34), bevel=0.02, mat=m_chassis, parent=root)
    add_box("HDD_BayFloor", (1.84, 2.66, 0.04), loc=(0, 0, 0.24), bevel=0.01, mat=m_bay, parent=root)

    # Rear SATA connector + gold pins
    add_box("HDD_SATA", (0.85, 0.14, 0.14), loc=(0.25, -1.49, 0.14), bevel=0.015, mat=m_black, parent=root)
    for i in range(7):
        add_box(f"HDD_Pin_{i}", (0.04, 0.10, 0.03), loc=(-0.05 + i * 0.10, -1.53, 0.14), bevel=0.003, mat=m_gold, parent=root)

    # 6 Stainless Torx Corner Screws
    for sx in (-0.92, 0.92):
        for sy in (-1.31, 0.0, 1.31):
            add_cyl(f"HDD_Screw_{sx}_{sy}", 0.050, 0.04, loc=(sx, sy, 0.50), verts=16, bevel=0.005, mat=m_spindle, parent=root)

    # Spinning Magnetic Platter Stack
    platter_pivot = bpy.data.objects.new("HDD_PlatterPivot", None)
    bpy.context.collection.objects.link(platter_pivot)
    platter_pivot.parent = root
    platter_pivot.location = (0.0, 0.34, 0.32)

    add_cyl("HDD_CopperCore", 0.34, 0.06, loc=(0, 0, -0.02), verts=48, bevel=0.006, mat=m_copper, parent=platter_pivot)
    add_cyl("HDD_PlatterBot", 0.87, 0.025, loc=(0, 0, 0.02), verts=72, bevel=0.005, mat=m_platter, parent=platter_pivot)
    add_cyl("HDD_PlatterTop", 0.87, 0.028, loc=(0, 0, 0.09), verts=72, bevel=0.005, mat=m_platter, parent=platter_pivot)

    # Crisp radial data sector bars so 7200 RPM spin reads super clearly!
    for a in range(0, 360, 45):
        rad = math.radians(a)
        add_box(
            f"HDD_TrackMark_{a}", (0.34, 0.022, 0.005),
            loc=(math.cos(rad) * 0.57, math.sin(rad) * 0.57, 0.107),
            rot=(0, 0, rad), bevel=0.001, mat=m_track_accent, parent=platter_pivot,
        )
    # Center Spindle Clamp + 6 Mini Bolts
    add_cyl("HDD_SpindleHub", 0.25, 0.15, loc=(0, 0, 0.06), verts=48, bevel=0.012, mat=m_spindle, parent=platter_pivot)
    add_cyl("HDD_SpindleCap", 0.10, 0.17, loc=(0, 0, 0.065), verts=32, bevel=0.008, mat=m_bay, parent=platter_pivot)
    for k in range(6):
        ang = math.radians(k * 60)
        add_cyl(
            f"HDD_HubBolt_{k}", 0.025, 0.03,
            loc=(math.cos(ang) * 0.17, math.sin(ang) * 0.17, 0.145),
            verts=12, bevel=0.003, mat=m_chassis, parent=platter_pivot,
        )

    # Pivoting Voice-Coil Actuator Arm Assembly — calibrated so gold head sweeps STRICTLY over magnetic tracks!
    actuator_pivot = bpy.data.objects.new("HDD_ActuatorPivot", None)
    bpy.context.collection.objects.link(actuator_pivot)
    actuator_pivot.parent = root
    actuator_pivot.location = (-0.56, -0.78, 0.435)

    add_cyl("HDD_ActBearing", 0.18, 0.18, loc=(0, 0, -0.02), verts=36, bevel=0.01, mat=m_spindle, parent=actuator_pivot)
    add_box("HDD_VoiceCoil", (0.36, 0.40, 0.09), loc=(-0.10, -0.32, 0.0), rot=(0, 0, math.radians(-16)), bevel=0.02, mat=m_copper, parent=actuator_pivot)
    add_box("HDD_MagnetPlate", (0.56, 0.46, 0.06), loc=(-0.64, -1.14, 0.31), rot=(0, 0, math.radians(-16)), bevel=0.02, mat=m_magnet, parent=root)

    # Arm points along local +Y (rotated cleanly by actuator_pivot.rotation_euler.z!)
    add_box("HDD_ArmBase", (0.18, 0.56, 0.052), loc=(0.0, 0.30, 0.012), bevel=0.01, mat=m_arm, parent=actuator_pivot)
    add_box("HDD_ArmTip", (0.085, 0.48, 0.030), loc=(0.0, 0.78, 0.016), bevel=0.006, mat=m_spindle, parent=actuator_pivot)
    # Gold Read/Write Head at (0, 1.02) -> distance ~1.02 from pivot (-0.56, -0.78) sweeps cleanly over platter track radius 0.38..0.82!
    add_box("HDD_ReadHead", (0.075, 0.11, 0.036), loc=(0.0, 1.03, 0.008), bevel=0.005, mat=m_gold, parent=actuator_pivot)

    # Vivid Crimson Head-Crash Warning Ring right around the floating gold read head (above platter!)
    crash_ring = add_cyl("HDD_CrashRing", 0.24, 0.014, loc=(0.0, 1.03, 0.002), verts=44, bevel=0.002, mat=m_crash_glow, parent=actuator_pivot)

    # Translucent Frosted X-Ray Aluminum Top Cover
    lid = add_box("HDD_TopLid", (2.09, 2.93, 0.070), loc=(0, 0, 0.535), bevel=0.03, mat=m_lid_xray, parent=root)

    return {
        "root": root,
        "platter": platter_pivot,
        "actuator": actuator_pivot,
        "lid": lid,
        "lid_mat": m_lid_xray,
        "crash_ring": crash_ring,
        "crash_mat": m_crash_glow,
    }


def build_ssd(parent_loc=(1.22, 0.0, 0.0)):
    """Detailed sleek 2.5-inch SSD with central-corridor PCB bus routing (ZERO chip clipping!)."""
    root = bpy.data.objects.new("SSD_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = parent_loc

    m_shell_bot = make_mat("SSD_Chassis", (0.08, 0.10, 0.13), metallic=0.62, roughness=0.32)
    m_pcb = make_mat("SSD_PCB", (0.02, 0.24, 0.17), metallic=0.12, roughness=0.38)
    m_controller = make_mat("SSD_Controller", (0.78, 0.82, 0.88), metallic=0.94, roughness=0.16)
    m_nand = make_mat("SSD_NANDChip", (0.04, 0.05, 0.07), metallic=0.18, roughness=0.32)
    m_gold = make_mat("SSD_Gold", (0.96, 0.74, 0.16), metallic=0.95, roughness=0.20)
    m_trace = make_mat("SSD_Trace", (0.08, 0.74, 0.66), metallic=0.65, roughness=0.24, emission=(0.05, 0.55, 0.50), emission_strength=0.35)
    m_pulse_cyan = make_mat("SSD_PulseCyan", (0.10, 0.90, 1.0), roughness=0.12, emission=(0.10, 0.92, 1.0), emission_strength=11.0)
    m_pulse_gold = make_mat("SSD_PulseGold", (1.0, 0.82, 0.10), roughness=0.12, emission=(1.0, 0.84, 0.12), emission_strength=10.5)
    m_black = make_mat("SSD_PortBlack", (0.03, 0.03, 0.04), roughness=0.55)
    m_lid_xray = make_xray_shell_mat("SSD_Lid_XRay", base_color=(0.24, 0.30, 0.38), alpha=0.14)

    # Slim Anodized Aluminum Case
    add_box("SSD_Base", (1.72, 2.48, 0.12), loc=(0, 0, 0.06), bevel=0.03, mat=m_shell_bot, parent=root)
    add_box("SSD_RimL", (0.09, 2.48, 0.14), loc=(-0.815, 0, 0.16), bevel=0.015, mat=m_shell_bot, parent=root)
    add_box("SSD_RimR", (0.09, 2.48, 0.14), loc=(0.815, 0, 0.16), bevel=0.015, mat=m_shell_bot, parent=root)
    add_box("SSD_RimT", (1.72, 0.10, 0.14), loc=(0, 1.19, 0.16), bevel=0.015, mat=m_shell_bot, parent=root)
    add_box("SSD_RimB", (1.72, 0.10, 0.14), loc=(0, -1.19, 0.16), bevel=0.015, mat=m_shell_bot, parent=root)

    # SATA Connector + Gold Pins
    add_box("SSD_SATA", (0.76, 0.12, 0.09), loc=(0.0, -1.27, 0.10), bevel=0.012, mat=m_black, parent=root)
    for i in range(8):
        add_box(f"SSD_Pin_{i}", (0.036, 0.09, 0.024), loc=(-0.28 + i * 0.08, -1.31, 0.10), bevel=0.002, mat=m_gold, parent=root)

    # Deep Emerald Fiberglass PCB
    add_box("SSD_PCB", (1.50, 2.20, 0.045), loc=(0, 0.0, 0.135), bevel=0.008, mat=m_pcb, parent=root)

    # Central Titanium Controller IC + Cyan LED
    add_box("SSD_CtrlBase", (0.48, 0.48, 0.06), loc=(0.0, -0.60, 0.18), bevel=0.012, mat=m_nand, parent=root)
    add_box("SSD_CtrlCap", (0.38, 0.38, 0.03), loc=(0.0, -0.60, 0.215), bevel=0.008, mat=m_controller, parent=root)
    add_cyl("SSD_CtrlLED", 0.038, 0.015, loc=(0.13, -0.47, 0.232), verts=20, bevel=0.002, mat=m_pulse_cyan, parent=root)

    # DRAM Cache Chip
    add_box("SSD_DRAM", (0.30, 0.24, 0.045), loc=(-0.48, -0.60, 0.178), bevel=0.008, mat=m_nand, parent=root)

    # 4 Prominent 3D TLC NAND Flash Packages placed cleanly on left & right of a wide CENTRAL BUS CORRIDOR!
    nand_coords = [(-0.41, 0.14), (0.41, 0.14), (-0.41, 0.72), (0.41, 0.72)]
    for idx, (nx, ny) in enumerate(nand_coords):
        add_box(f"SSD_NAND_{idx}", (0.52, 0.42, 0.068), loc=(nx, ny, 0.19), bevel=0.012, mat=m_nand, parent=root)
        add_box(f"SSD_NAND_Band_{idx}", (0.40, 0.048, 0.006), loc=(nx, ny - 0.11, 0.226), bevel=0.001, mat=m_gold, parent=root)

    # Clean Central-Corridor Bus Traces (x = -0.055 and x = +0.055 -> NEVER collide with NAND chips!)
    trace_paths = [
        ((0.0, -1.10),   (0.0, -0.84)),     # SATA -> Controller
        ((-0.055, -0.36), (-0.055, 0.72)),  # Left central bus
        ((0.055, -0.36),  (0.055, 0.72)),   # Right central bus
        ((-0.055, 0.14),  (-0.15, 0.14)),   # Branch -> NAND 0
        ((0.055, 0.14),   (0.15, 0.14)),    # Branch -> NAND 1
        ((-0.055, 0.72),  (-0.15, 0.72)),   # Branch -> NAND 2
        ((0.055, 0.72),   (0.15, 0.72)),    # Branch -> NAND 3
    ]
    for idx, ((x0, y0), (x1, y1)) in enumerate(trace_paths):
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        add_box(f"SSD_Trace_{idx}", (length, 0.028, 0.012), loc=(mx, my, 0.163), rot=(0, 0, ang), bevel=0.002, mat=m_trace, parent=root)

    # Gold SMD Capacitors neatly along outer left/right rails
    for i in range(6):
        add_box(f"SSD_CapL_{i}", (0.055, 0.032, 0.030), loc=(-0.70, -0.92 + i * 0.36, 0.17), bevel=0.004, mat=m_gold, parent=root)
        add_box(f"SSD_CapR_{i}", (0.055, 0.032, 0.030), loc=(0.70, -0.92 + i * 0.36, 0.17), bevel=0.004, mat=m_gold, parent=root)

    # 6 Sleek Glowing Electronic Data Pulses riding STRICTLY inside the open central bus corridor!
    pulses = []
    for i in range(6):
        mat = m_pulse_cyan if i % 2 == 0 else m_pulse_gold
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.034, location=(0, -0.60, 0.176))
        p = bpy.context.active_object
        p.name = f"SSD_Pulse_{i}"
        bpy.ops.object.shade_smooth()
        p.data.materials.append(mat)
        p.parent = root
        pulses.append(p)

    # Translucent Frosted X-Ray Top Shell
    lid = add_box("SSD_TopLid", (1.72, 2.48, 0.055), loc=(0, 0, 0.255), bevel=0.025, mat=m_lid_xray, parent=root)

    return {
        "root": root,
        "lid": lid,
        "lid_mat": m_lid_xray,
        "pulses": pulses,
    }


def setup_camera():
    bpy.ops.object.camera_add(location=(0, -8.5, 6.0))
    cam = bpy.context.active_object
    cam.name = "StudioCamera"
    cam.data.lens = 48.0
    cam.data.sensor_width = 36.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 3.5

    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0, 0, 0.25)

    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    cam.data.dof.focus_object = target

    bpy.context.scene.camera = cam
    return cam, target


def set_xray_strength(mat, value):
    node = mat.node_tree.nodes.get("XRayAlphaScale")
    if node:
        node.inputs[1].default_value = value


def set_crash_glow(mat, alpha, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Alpha"].default_value = alpha
        bsdf.inputs["Emission Strength"].default_value = strength


def animate_pulses(pulses, u):
    """Move 6 glowing electron packets strictly along open central PCB bus corridors."""
    lanes = [
        (0.0,    -1.10, -0.84),
        (-0.055, -0.36,  0.72),
        (0.055,  -0.36,  0.72),
        (-0.055,  0.72, -0.36),
        (0.055,   0.72, -0.36),
        (0.0,    -0.84, -1.10),
    ]
    for i, p in enumerate(pulses):
        t = (u * 3.0 + i * 0.17) % 1.0
        lx, y0, y1 = lanes[i % len(lanes)]
        p.location = (lx, y0 + (y1 - y0) * t, 0.176)


def apply_shot_frame(shot_name, f, total_f, cam, target, hdd, ssd):
    u = (f - 1) / max(1, total_f - 1)
    s = u * u * (3.0 - 2.0 * u)

    hdd["root"].location = (-1.18, 0.0, 0.0)
    hdd["root"].rotation_euler = (0, 0, 0)
    ssd["root"].location = (1.18, 0.0, 0.0)
    ssd["root"].rotation_euler = (0, 0, 0)
    hdd["lid"].location = (0, 0, 0.535)
    ssd["lid"].location = (0, 0, 0.255)
    cam.data.shift_y = 0.0
    cam.data.lens = 48.0
    cam.data.dof.aperture_fstop = 3.5
    set_crash_glow(hdd["crash_mat"], 0.0, 0.0)

    if shot_name == "shot1_duo":
        # Wide clean hero comparison: 100% of BOTH HDD & SSD framed cleanly with breathing margins!
        hdd["root"].location = (-1.14, 0.0, 0.0)
        hdd["root"].rotation_euler = (0, 0, math.radians(-6))
        ssd["root"].location = (1.16, 0.0, 0.0)
        ssd["root"].rotation_euler = (0, 0, math.radians(6))

        # Gently preview translucent X-Ray shells transitioning in
        xray = 0.82 - s * 0.42
        set_xray_strength(hdd["lid_mat"], xray)
        set_xray_strength(ssd["lid_mat"], xray)
        hdd["platter"].rotation_euler = (0, 0, -u * math.tau * 3.0)
        hdd["actuator"].rotation_euler = (0, 0, math.radians(-18 + math.sin(u * math.tau * 2.0) * 8))
        animate_pulses(ssd["pulses"], u)

        angle = math.radians(-16 + s * 32)
        dist = 9.2 - s * 0.8
        cam.location = (math.sin(angle) * dist, -math.cos(angle) * dist, 6.2 - s * 0.5)
        target.location = (0.0, 0.0, 0.22)
        cam.data.lens = 44.0
        cam.data.shift_y = 0.02

    elif shot_name == "shot2_hdd_xray":
        # Hero mechanical HDD X-Ray cutaway: lid turns frosted X-Ray & lifts cleanly,
        # platter spins fast, actuator head sweeps strictly across magnetic track surface!
        hdd["root"].location = (0.0, 0.0, 0.0)
        ssd["root"].location = (8.0, 0.0, 0.0)
        open_p = min(1.0, u / 0.20)
        open_ease = open_p * open_p * (3.0 - 2.0 * open_p)
        set_xray_strength(hdd["lid_mat"], 0.95 - open_ease * 0.82)
        hdd["lid"].location = (0, 0, 0.535 + open_ease * 0.45)

        hdd["platter"].rotation_euler = (0, 0, -u * math.tau * 10.0)
        # Pivot at (-0.56, -0.78), platter center at (0, 0.34).
        # At rot_z = -24 deg -> arm tips point (+0.41, +0.93) => world (-0.15, +0.15) -> radius 0.24 (inner edge).
        # At rot_z = -38 deg -> arm tips point (+0.63, +0.81) => world (+0.07, +0.03) -> radius 0.32..0.72 (SWEET SPOT!).
        # At rot_z = -52 deg -> arm tips point (+0.81, +0.63) => world (+0.25, -0.15) -> radius 0.55 (outer tracks!).
        if u < 0.62:
            arm_deg = -42.0 + math.sin(u * math.tau * 4.0) * 11.0  # sweeps -53 deg .. -31 deg strictly over data tracks!
        else:
            crash_u = (u - 0.62) / 0.38
            arm_deg = -44.0 + math.sin(crash_u * math.tau * 14.0) * 3.2
            pulse = 0.60 + 0.40 * math.sin(crash_u * math.tau * 6.0)
            set_crash_glow(hdd["crash_mat"], 0.90 * pulse, 14.0 * pulse)
        hdd["actuator"].rotation_euler = (0, 0, math.radians(arm_deg))

        angle = math.radians(-24 + s * 46)
        dist = 5.6 - s * 0.9
        cam.location = (math.sin(angle) * dist, -math.cos(angle) * dist, 4.45 - s * 0.95)
        target.location = (0.0, 0.08, 0.35)
        cam.data.lens = 54.0
        cam.data.shift_y = 0.01

    elif shot_name == "shot3_ssd_xray":
        # Hero SSD X-Ray cutaway: sleek cover turns translucent & lifts gently,
        # exposing emerald PCB, silver Controller IC, 4 NAND Flash chips, & glowing central bus pulses!
        ssd["root"].location = (0.0, 0.0, 0.0)
        hdd["root"].location = (-8.0, 0.0, 0.0)
        open_p = min(1.0, u / 0.20)
        open_ease = open_p * open_p * (3.0 - 2.0 * open_p)
        set_xray_strength(ssd["lid_mat"], 0.95 - open_ease * 0.83)
        ssd["lid"].location = (0, 0, 0.255 + open_ease * 0.30)
        animate_pulses(ssd["pulses"], u * 1.8)

        angle = math.radians(22 - s * 44)
        dist = 4.9 - s * 0.75
        cam.location = (math.sin(angle) * dist, -math.cos(angle) * dist, 3.95 - s * 0.75)
        target.location = (0.0, 0.04, 0.18)
        cam.data.lens = 54.0
        cam.data.shift_y = 0.01

    elif shot_name == "shot4_dual_xray":
        # Editorial signature overhead X-Ray studio view:
        # 100% of BOTH translucent HDD & SSD framed cleanly inside lower-middle third
        # so the white-cream Stacked Bar Chart card sits in the calm upper half with ZERO overlap!
        hdd["root"].location = (-1.12, 0.0, 0.0)
        hdd["root"].rotation_euler = (0, 0, math.radians(-5))
        ssd["root"].location = (1.14, 0.0, 0.0)
        ssd["root"].rotation_euler = (0, 0, math.radians(5))
        set_xray_strength(hdd["lid_mat"], 0.14)
        set_xray_strength(ssd["lid_mat"], 0.14)
        hdd["platter"].rotation_euler = (0, 0, -u * math.tau * 5.0)
        hdd["actuator"].rotation_euler = (0, 0, math.radians(-42 + math.sin(u * math.tau * 2.0) * 10))
        animate_pulses(ssd["pulses"], u * 1.5)

        angle = math.radians(-12 + s * 24)
        dist = 9.0
        cam.location = (math.sin(angle) * dist, -math.cos(angle) * dist, 6.9)
        target.location = (0.0, 0.0, 0.18)
        cam.data.lens = 44.0
        cam.data.shift_y = 0.18  # Places BOTH drives cleanly in lower-middle below data card!
        cam.data.dof.aperture_fstop = 2.8


SHOT_FRAMES = {
    "shot1_duo": 96,         # 4.0s @ 24fps (smooth 0.44x slow-orbit -> 9.1s!)
    "shot2_hdd_xray": 144,   # 6.0s @ 24fps (smooth 0.38x slow-orbit -> 15.8s!)
    "shot3_ssd_xray": 132,   # 5.5s @ 24fps (smooth 0.36x slow-orbit -> 15.3s!)
    "shot4_dual_xray": 96,   # 4.0s @ 24fps (calm studio orbit under data card + CTA!)
}


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    clear_scene()
    scene = bpy.context.scene
    setup_studio(scene, samples=args.samples, res_scale=args.res_scale)
    hdd = build_hdd()
    ssd = build_ssd()
    cam, target = setup_camera()

    shots_to_run = list(SHOT_FRAMES.keys()) if args.shot == "all" else [args.shot]

    if args.mode == "preview":
        for sh in shots_to_run:
            total = SHOT_FRAMES[sh]
            sample_frames = [int(total * 0.55)]
            if sh == "shot2_hdd_xray":
                sample_frames.append(int(total * 0.85))
            for f in sample_frames:
                apply_shot_frame(sh, f, total, cam, target, hdd, ssd)
                bpy.context.view_layer.update()
                out_jpg = os.path.join(args.out_dir, f"v2_{sh}_f{f:03d}.jpg")
                scene.render.filepath = out_jpg
                bpy.ops.render.render(write_still=True)
                print(f"[PREVIEW OK] {out_jpg}", flush=True)
    else:
        for sh in shots_to_run:
            total = SHOT_FRAMES[sh]
            seq_dir = os.path.join(args.out_dir, f"frames_{sh}")
            os.makedirs(seq_dir, exist_ok=True)
            for f in range(1, total + 1):
                apply_shot_frame(sh, f, total, cam, target, hdd, ssd)
                bpy.context.view_layer.update()
                scene.render.filepath = os.path.join(seq_dir, f"f_{f:04d}.jpg")
                bpy.ops.render.render(write_still=True)
                if f % 20 == 0 or f == total:
                    print(f"[{sh}] {f}/{total} rendered", flush=True)
            print(f"[SHOT DONE] {sh} ({total} frames) -> {seq_dir}", flush=True)


if __name__ == "__main__":
    main()
