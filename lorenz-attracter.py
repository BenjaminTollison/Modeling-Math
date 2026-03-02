import numpy as np
from manim import *
from scipy.integrate import solve_ivp


def Lorenz_system_of_equations(
  time:float,
  state:np.array,
  constants:np.array = np.array([10,28,8/3])
  ):

  sigma, rho, beta = constants
  x, y, z = state
  dxdt = sigma * (y-x)
  dydt = x * (rho - z) - y
  dzdt = x * y - beta * z

  return np.array(dxdt, dydt, dzdt)

def ODE_solution_lorenz(function:Lorenz_system_of_equations, intital_state:np.array, time:float, time_step = 0.01):
  solution = solve_ivp(
    function,
    time_span = (0,time),
    y0 = intital_state,
    t_eval = np.arange(0,time,time_step)
  )
  return solution.y.T

class LorenzAttractor(InteractiveScene):
  def construct(self):
    ### Axis
    axis = ThreeDAxes()