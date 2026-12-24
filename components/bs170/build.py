"""BS170 N-channel MOSFET, TO-92. Units: mm. TO-92 lead spacing (1.27 mm) and body from the KiCad TO-92 footprint."""
import kit, fam
kit.start()
fam.to92(['D', 'G', 'S'], 'BS170')
kit.export()
