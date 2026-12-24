"""TIP31C NPN power transistor, TO-220. Units: mm. TO-220 outline and lead spacing from the KiCad TO-220-3 footprint."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'TIP31C')
kit.export()
