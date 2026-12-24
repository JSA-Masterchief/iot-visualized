"""Panasonic CR2032 lithium coin cell. Units: mm. 20.0 mm diameter x 3.2 mm (max) from the Panasonic datasheet."""
import kit
kit.start()
P = kit.palette()
kit.cyl("can", 10.0, 2.7, 0, 0, 0, P["steel"], 96)
kit.cyl("lip", 9.2, 0.5, 0, 0, 2.7, P["steel"], 96)
kit.cyl("gasket", 8.6, 0.4, 0, 0, -0.3, P["plastic"], 96)
kit.cyl("minus", 8.2, 0.2, 0, 0, -0.5, P["tin"], 96)
kit.text("CR2032", 3.0, 0, 1.5, 3.21, kit.mat("ink", (0.25, 0.25, 0.25), 0, .5))
kit.text("3V  +", 2.4, 0, -2.5, 3.21, kit.mat("ink", (0.25, 0.25, 0.25), 0, .5))
kit.part_anchor("cell", 0, 0, 5.0)
kit.pin_anchor("PLUS", 7.0, 6.0, 3.4)
kit.pin_anchor("MINUS", -7.0, -6.0, -0.6)
kit.export()
