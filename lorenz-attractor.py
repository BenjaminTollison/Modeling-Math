import numpy as np
from manim import *
from scipy.integrate import solve_ivp


def Lorenz_system_of_equations(
  time:float,
  state,
  constants = np.array([10,28,8/3])
  ):

  sigma, rho, beta = constants
  x, y, z = state
  dxdt = sigma * (y-x)
  dydt = x * (rho - z) - y
  dzdt = x * y - beta * z

  return np.array([dxdt, dydt, dzdt])

def ODE_solution_lorenz(function, intital_state:list, time:float, time_step = 0.01):
  solution = solve_ivp(
    function,
    t_span = (0,time),
    y0 = intital_state,
    t_eval = np.arange(0,time,time_step)
  )
  return solution.y.T

class LorenzAttractor(ThreeDScene):
  def construct(self):
    ### Axis
    axes = ThreeDAxes(
      x_range=(-50,50,5),
      y_range=(-50,50,5),
      z_range=(0,50,5)
    )

    total_time = 20


    ### Display
    self.set_camera_orientation(phi=43*DEGREES,theta=120*DEGREES,gamma=1*DEGREES,zoom=1.1)
    axes.center()
    self.add(axes)
    self.begin_ambient_camera_rotation()
    number_of_curves = 10
    colors = color_gradient([BLUE,WHITE],number_of_curves)
    curves = VGroup()
    epsilon = 1e-3
    states = [[10,10+i*epsilon,10-i*epsilon] for i in range(number_of_curves)]
    for state,color in zip(states,colors):
      points = ODE_solution_lorenz(Lorenz_system_of_equations,state,total_time)
      curve = VMobject().set_points_as_corners(axes.coords_to_point(points))
      curve.set_stroke(color,2)
      curves.add(curve)
    
    dots = VGroup(Dot(color=color) for color in colors)
    def update_dot(dots):
      for dot,curve in zip(dots, curves):
        dot.move_to(curve.get_end())
    
    dots.add_updater(update_dot)

    # Equations
    equations = MathTex(r"\begin{cases} \frac{\mathrm{d} x}{\mathrm{~d} t}=\sigma(y-x) \\ \frac{\mathrm{d} y}{\mathrm{~d} t}=x(\rho-z)-y, \\ \frac{\mathrm{~d} z}{\mathrm{~d} t}=x y-\beta z . \end{cases}")
    self.add_fixed_in_frame_mobjects(equations)
    equations.to_corner(UL)
    self.play(DrawBorderThenFill(equations))
    self.add(dots)
    
    self.play(
      *(Create(curve,rate_func = linear) for curve in curves),
      run_time = total_time
    )