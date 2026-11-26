""" GPS module """
def gps_module(entry) -> float:
    """ Class that returns the gps module data """
    latitud = 9000,0000
    longitud = 0000,0000
    altitude = 0

    if entry == 0:
        return latitud
    if entry == 1:
        return longitud
    if entry == 2:
        return altitude 
    return None
