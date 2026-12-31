"""onsemi / Fairchild FQP50N06 (FQP50N06 Rev A2), TO-220. Units: mm. Pins left to right G D S (front view, leads down); the metal tab is the drain."""
import kit, fam
kit.start()
fam.to220(["G", "D", "S"], 'FQP50N06')
kit.export()
