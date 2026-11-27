import physics_formulas as pf

class Rocket: #(mass, thrust, longitude, latitude, altitude):
    """ . """
    def thrust_direction(self, t, position):
        """ . """
        direction = 0

        return direction
    
    def thrust(self, t):
        """ . """
        while t:
            thrust = 10

        return thrust

    def engine_acceleration(self, position, mass, t):
        """ . """

        thrust_direction = self.thrust_direction(t, position)
        a = self.thrust(t) / mass * thrust_direction

        return a
