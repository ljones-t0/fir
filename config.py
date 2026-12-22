import numpy as np
import pre_filters

attenuation = -144 # 24 bits in dB
ntaps = 128         # length of FIR taps h
decimation = 4     # nulls at f = 1/M, 2/M, 3/M

# normalized frequency [0, 0.5] keep a gap between edges
f_pass = 0.5/decimation*0.50
f_trans_l = 0*0.22
f_trans_r = 0*0.245
f_stop = 0.5/decimation

plot = True
file = False

def H(f):
    '''The selected pre-filter transfer function'''
    return pre_filters.cic(f, M=16)**7
    # return pre_filters.chebyshev_cic(f, M=8, N=5, gamma=(32*5)**0.5)*pre_filters.cic(f, M=8)
    # return pre_filters.my_poly(pre_filters.cic(f, M=2))
    # return pre_filters.my_other_poly(pre_filters.cic(f, M=8))
    # return pre_filters.chebyshev_cic(f, M=16, N=7, gamma=8)

def passband_mag(f):
    return 1/H(f)

def transitionband_mag(f):
    return 0

def stopband_mag(f):
    return 0

def passband_weight(f):
    return 2000

def transitionband_weight(f):
    return H(1-f)/10**(attenuation/20)

def stopband_weight(f):
    return H(f)/10**(attenuation/20)

bands = (
    [0,         f_pass,    passband_mag,       passband_weight],
    # [f_trans_l, f_trans_r, transitionband_mag, transitionband_weight],
    [f_stop,    0.5,       stopband_mag,       stopband_weight]
)

bits = 28

def quantizer_weights(f):
    return np.where(f <= f_stop, 1, 1e10)
