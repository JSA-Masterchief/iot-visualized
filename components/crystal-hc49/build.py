"""Abracon AB series quartz crystal, HC-49/U. Units: mm. Body 11.5 x 5.0 x 13.46 mm from the Abracon datasheet; lead spacing 4.88 mm (HC-49 standard) approximate."""
import kit
kit.start()
P = kit.palette()
can = kit.box("can", 11.5, 5.0, 13.46 - 1.0, 0, 0, 1.0, P["crystal"], 2.2)
kit.box("base", 11.5, 5.0, 1.0, 0, 0, 0, P["ic"], 0.3)
t = kit.text("16.000", 1.6, 0, -2.52, 8.0, P["ic"]); t.rotation_euler[0] = 1.5708
kit.part_anchor("can", 0, 0, 14.8)
kit.part_anchor("quartz", 0, -2.6, 5.0)
for x, nm in ((-2.44, "X1"), (2.44, "X2")):
    kit.cyl(f"lead_{nm}", 0.25, 12.0, x, 0, -12.0, P["tin"], 12)
    kit.pin_anchor(nm, x, 0, -13.5)
kit.export()
