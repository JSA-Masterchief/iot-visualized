"""WIMA MKS 2 100 nF (0.1 uF), 100 VDC, PET film, 5 mm pitch (PCM 5), radial. Units: mm.
Body 7.2 mm long along the lead row, 2.5 mm thick, 6.5 mm high, from the WIMA MKS 2 table (part MKS2D031001A00).
The wire gauge and the lead length are approximate: the table does not give them."""
import kit
kit.start()
P = kit.palette()
red = kit.mat("film", (0.75, 0.1, 0.08), 0, .5)
kit.box("body", 7.2, 2.5, 6.5, 0, 0, 0.0, red, 0.3)
kit.part_anchor("body", 0, 0, 6.5)
for x, nm in ((-2.5, "P1"), (2.5, "P2")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 6.0, x, 0, -6.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -6.5)
kit.export()
