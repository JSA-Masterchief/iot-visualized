"""5 mm RGB LED, common cathode. Units: mm.
Four leads at 1.27 mm (KiCad LED_D5.0mm-4_RGB); lead order R, cathode, G, B with the cathode
longest (SparkFun COM-00105). Body height and lead lengths are approximate."""
import kit
kit.start()
P = kit.palette()
milk = kit.glass("epoxy_clear", (0.9, 0.9, 0.95), 0.35)
kit.cyl("flange", 2.9, 1.0, 0, 0, 0, milk, 48)
kit.cyl("body", 2.5, 5.2, 0, 0, 1.0, milk, 48)
kit.dome("tip", 2.5, 0, 0, 6.2, milk)
for x, col in ((-0.7, (1, .1, .1)), (0.0, (.1, 1, .2)), (0.7, (.15, .3, 1))):
    kit.box("die", 0.35, 0.35, 0.2, x, 0, 5.0, kit.mat(f"die{x}", col, 0, .3))
kit.box("cup", 2.2, 1.0, 0.5, 0, 0, 4.5, P["steel"])
kit.part_anchor("dies", 0, 0, 6.6)
kit.part_anchor("lens", 0, 0, 9.0)
for i, (nm, ln) in enumerate((("R", 18.0), ("K", 20.0), ("G", 17.0), ("B", 16.0))):
    x = -1.905 + i * 1.27
    kit.box(f"lead_{nm}", 0.45, 0.45, ln, x, 0, -ln + 0.6, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - (1.5 if i % 2 == 0 else 4.0))
kit.export()
