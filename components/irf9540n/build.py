"""IRF9540N P-channel power MOSFET, TO-220. Units: mm. TO-220 outline and lead spacing from the KiCad TO-220-3 footprint."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRF9540N')
kit.export()
