"""Adafruit 1201 vibrating mini motor disc. Units: mm. 10 mm diameter, 2.7 mm thick from the page; wire length approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("disc", 5.0, 2.7, 0, 0, 0, P["steel"], 48)
kit.cyl("wire_RED", 0.4, 25.0, 17.5, -1.2, 1.2, kit.mat("w_red", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
kit.cyl("wire_BLUE", 0.4, 25.0, 17.5, 1.2, 1.2, kit.mat("w_blue", (0.1, 0.2, 0.85), 0, .5), 12, axis="X")
kit.part_anchor("disc", 0, 0, 3.5)
kit.pin_anchor("RED", 30.5, -1.2, 1.2)
kit.pin_anchor("BLUE", 30.5, 1.2, 1.2)
kit.export()
