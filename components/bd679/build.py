"""STMicroelectronics BD679 NPN Darlington (BD6xxx datasheet), SOT-32. Units: mm. Approximate TO-126 (SOT-32) outline, the same custom model as BD139. Lead positions left to right
follow the datasheet pin numbers, flat face toward you. Body, tab and lead sizes are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 7.6, 2.7, 11.0, 0, 0, 3.0, P["plastic"], 0.3)
kit.box("tab", 7.6, 0.6, 8.0, 0, -1.65, 5.0, P["steel"], 0.1)
kit.part_anchor("die", 0, 0, 9.5)
kit.part_anchor("tab", 0, -2.0, 9.0)
for x, nm in [(-2.28, 'B'), (0.0, 'C'), (2.28, 'E')]:
    kit.box(f"lead_{nm}", 0.8, 0.5, 14.0, x, 0, -11.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -12.5)
kit.export()
