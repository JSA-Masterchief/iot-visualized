"""Same Sky CEB-27D44 piezo diaphragm, 27 mm disc. Units: mm. Diameter 27 mm and 0.51 mm thickness from the datasheet;
the ceramic layer and the wire leads are approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("brass", 13.5, 0.3, 0, 0, 0, P["gold"], 64)
kit.cyl("ceramic", 10.0, 0.21, 0, 0, 0.3, kit.mat("ceramic", (0.6, 0.6, 0.6), 0, .5), 64)
kit.part_anchor("ceramic", 0, 0, 0.5)
kit.cyl("lead_1", 0.25, 40.0, -13.5, 0, 0.2, P["tin"], 12, axis="X")
kit.cyl("lead_2", 0.25, 40.0, -13.5, 1.2, 0.2, P["tin"], 12, axis="X")
kit.pin_anchor("W1", -34.0, 0, 0.2)
kit.pin_anchor("W2", -34.0, 1.2, 0.2)
kit.export()
