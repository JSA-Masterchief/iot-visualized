"""1N4007 rectifier diode, DO-41. Units: mm.
Body 5.2 x 2.7 mm and 10.16 mm bend spacing from KiCad D_DO-41_SOD81; cathode band per Vishay."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 5.2, 1.35, 10.16, Z, P["ic"], P["tin"], 0.43)
kit.band("cathode_band", 1.9, 1.37, 0.7, Z, kit.mat("band_silver", (0.75, 0.75, 0.75), 0.6, .4))
kit.part_anchor("band", 1.9, 0, Z + 2.2)
kit.part_anchor("junction", -0.6, 0, Z + 2.2)
kit.pin_anchor("A", -5.08, 0, -10.0)
kit.pin_anchor("K", 5.08, 0, -10.0)
kit.export()
