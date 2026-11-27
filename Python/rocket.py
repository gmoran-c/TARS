import physics_formulas as pf

class Rocket: #(mass, thrust, longitude, latitude, altitude):
    """ . """
    def __init__(
        self,
        max_thrust=100_000,
        burn_time = 30,
        ramp_up_time = 1,
        tail_off_time = 2,
    ):
    # Poner control de valores
        if max_thrust < 0:
            raise ValueError("max_thrust debe ser >= 0")
        if burn_time <= 0:
            raise ValueError("burn_time debe ser > 0")
        if ramp_up_time < 0 or tail_off_time < 0:
            raise ValueError("Los tiempos de transición deben ser >= 0")
        if ramp_up_time + tail_off_time > burn_time:
            raise ValueError("Las transiciones no pueden superar burn_time")

        self.max_thrust = max_thrust
        self.burn_time = burn_time
        self.ramp_up_time = ramp_up_time
        self.tail_off_time = tail_off_time

    @staticmethod
    def _smoothstep(x):
        return x * x * (3 - 2 * x)

    def thrust(self, t):
        """Empuje en newtons para el instante t, en segundos."""
        if t < 0 or t >= self.burn_time:
            return 0.0

        if self.ramp_up_time and t < self.ramp_up_time:
            x = t / self.ramp_up_time
            return self.max_thrust * self._smoothstep(x)

        tail_start = self.burn_time - self.tail_off_time
        if self.tail_off_time and t >= tail_start:
            x = (t - tail_start) / self.tail_off_time
            return self.max_thrust * (1 - self._smoothstep(x))
        
        return self.max_thrust

    def engine_acceleration(self, mass, t):
        """ . """

        if mass <= 0:
            raise ValueError("")

        a = self.thrust(t) / mass
        
        return a
    
    
