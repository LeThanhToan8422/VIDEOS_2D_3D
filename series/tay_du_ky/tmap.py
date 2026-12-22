import numpy as np
OLD = [0, 1.8, 8.0, 20.0, 22.4, 25.6, 32.6, 37.4, 41.0]
NEW = [0, 1.8, 9.0, 24.0, 26.4, 29.6, 37.0, 42.2, 45.8]
def to_old(t): return float(np.interp(t, NEW, OLD))
def to_new(o): return float(np.interp(o, OLD, NEW))
