import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

import firpm
import config
import fir
import quantize
import pre_filters

def dB(x):
    with np.errstate(divide='ignore'):
        return 20*np.log10(np.abs(x))

def factor_bands(bands, M):
    def desired(D):
        def d(f):
            q = pre_filters.cic(M*f, M)
            return D(f)/q if q else 0.0   # q == 0 only at nulls (stopband, D = 0)
        return d
    def weight(W):
        return lambda f: W(f) * abs(pre_filters.cic(M*f, M))
    return [(lo, hi, desired(D), weight(W)) for lo, hi, D, W in bands]

def main():
    # h = [ gamma = 8
    #     -8.817614344680536e-06, -5.0946666533047136e-05, -0.0001521924372414052, -0.00026413563297555953, -0.00012846480963490947,
    #     0.0008582284702447485,  0.0036653778686677185,  0.009453726116906536,   0.01921726387940259,     0.033350213211869484,
    #     0.051279193229667674,   0.07128890804859833,    0.0906493741404808,     0.10611311058878936,     0.11472916160610236,
    #     0.11472916160610236,    0.10611311058878936,    0.0906493741404808,     0.07128890804859833,     0.051279193229667674,
    #     0.033350213211869484,   0.01921726387940259,    0.009453726116906536,   0.0036653778686677185,   0.0008582284702447485,
    #     -0.00012846480963490947, -0.00026413563297555953, -0.0001521924372414052, -5.0946666533047136e-05, -8.817614344680536e-06,
    # ]
    # h = [ # gamma = 6
    #         -1.7819786787498515e-05, -0.00012607743574499786, -0.00048456876150648753, -0.0012860031339902989, -0.002550331355358759,
    #         -0.003801431697215918, -0.0038098497244407614, -0.0006375155145623701, 0.007883895249131578, 0.023322964183394967,
    #         0.04573736958710595, 0.0730474609282854, 0.10104558795440854, 0.12424319326117716, 0.1374331262461035,
    #         0.1374331262461035, 0.12424319326117716, 0.10104558795440854, 0.0730474609282854, 0.04573736958710595,
    #         0.023322964183394967, 0.007883895249131578, -0.0006375155145623701, -0.0038098497244407614, -0.003801431697215918,
    #         -0.002550331355358759, -0.0012860031339902989, -0.00048456876150648753, -0.00012607743574499786, -1.7819786787498515e-05
    # ]
    if config.decimation > 1:
        assert config.ntaps % 2 == 0
        M = config.decimation
        g = firpm.remez(config.ntaps - (2*M-1), factor_bands(config.bands, 2*M))
        g = np.array(g)
        g = g / g.sum()
        box = np.ones(2*M, dtype=np.int64)
        h = np.convolve(g, box)/(2*M)
    else:
        h = firpm.remez(config.ntaps, config.bands)
        h = np.array(h)

    h = h / h.sum()
    np.set_printoptions(suppress=True, threshold=np.inf, linewidth=np.inf)
    if not config.file:
        print("h = ", ', '.join(np.format_float_positional(x) for x in h))

    if config.decimation > 1:
        gq = np.round(2**config.bits * g).astype(np.int64)
        gq[len(gq)//2] += 2**config.bits - gq.sum()
        q = np.convolve(gq, box)
    else:
        #q = quantize.quantize(h, config.quantizer_weights(f), f, config.bits)
        q = np.round(2**config.bits * h).astype(np.int64)

    true_bits = int(1 + np.ceil(np.log2(np.max(np.abs(q)))))
    if config.file:
        fname = f"taps_N{config.ntaps}_M{config.decimation}.txt"
        with open(fname, "w") as fp:
            for x in q:
                fp.write(f"{true_bits}x\"{int(x) & ((1 << true_bits)-1):0{(true_bits+3)//4}X}\",\n")
        print(f"wrote {len(q)} taps to {fname}")
    else:
        print("q = ", ", ".join(str(int(x)) for x in q))
        print("q = ", ", ".join(f"0x{int(x) & ((1 << true_bits)-1):0{true_bits//4+1}x}" for x in q))
    print(f"log2 sum q = {np.log2(q.sum())}")
    print(f"log2 sum |q| = {np.log2(np.sum(np.abs(q)))}")
    print(f"log2 max |q| = {np.log2(np.max(np.abs(q)))}")
    print(f"bits = 1 + ceil(log2 max |q|) = {true_bits}")

    f = np.arange(0, 0.5, 1e-6)
    fir_f = fir.fir_tf(h=h, f=f)
    H_f = config.H(f)
    H_a = config.H(1-f)

    ripple = np.max(np.abs(fir_f[f<config.f_pass] * H_f[f<config.f_pass] - 1))+1
    atten =  np.max(np.abs(fir_f[f>config.f_stop] * H_f[f>config.f_stop]))
    print(f"passband ripple: {dB(ripple):.3f} dB")
    print(f"stopband attenuation: {dB(atten):.1f} dB")

    fir_q = fir.fir_tf(h=q/q.sum(), f=f)
    fir_r = fir.fir_tf(h=np.clip(2**-17*np.round(h*2**17), -2**17, 2**17-1), f=f)

    ripple = np.max(np.abs(fir_q[f<config.f_pass] * H_f[f<config.f_pass] - 1))+1
    atten =  np.max(np.abs(fir_q[f>config.f_stop] * H_f[f>config.f_stop]))
    print(f"passband ripple: {dB(ripple):.3f} dB")
    print(f"stopband attenuation: {dB(atten):.1f} dB")


    ### PLOT ###
    if config.plot:
        fig, (ax, axz) = plt.subplots(1, 2, figsize=(14, 5), width_ratios=[2, 1])
        plt.sca(ax)
        #plt.plot(f, dB(fir_f), label='FIR', color='C2', linestyle='-')
        #plt.plot(f, dB(fir_r), label='FIR Rounded', color='C4', linestyle='-')
        #plt.plot(f, dB(fir_q), label='FIR Quantized', color='C4', linestyle='-')
        plt.plot(f, dB(H_f), label='H', color='C0', linestyle='-')
        plt.plot(f, dB(H_a), label='H alias', color='C0', linestyle='--')
        plt.plot(f, dB(H_f*fir_f), label='H * FIR', color='C1', linestyle='-')
        plt.plot(f, dB(H_a*fir_f), label='H alias * FIR', color='C1', linestyle='--')
        #plt.plot(f, dB(H_f*fir_r), label='H * rounded FIR', color='C3', linestyle='-')
        #plt.plot(f, dB(H_a*fir_r), label='H alias * rounded FIR', color='C3', linestyle='--')
        plt.plot(f, dB(H_f*fir_q), label=f'H * {true_bits:.0f} bit FIR', color='C5', linestyle='-')
        plt.plot(f, dB(H_a*fir_q), label=f'H alias * {true_bits:.0f} bit FIR', color='C5', linestyle='--')
        plt.axhline(config.attenuation, label=f'{config.attenuation}dB', color='gray', linestyle='--')
        plt.axvline(config.f_stop, color='gray', linestyle='--')
        plt.axvspan(0,                config.f_pass,    color='gray', alpha=0.1, linewidth=0)
        plt.axvspan(config.f_trans_l, config.f_trans_r, color='gray', alpha=0.1, linewidth=0)
        plt.axvspan(config.f_stop,    0.5,              color='gray', alpha=0.1, linewidth=0)
        plt.ylim(-200, 20)
        plt.xlim(0, 0.5)
        ax.xaxis.set_major_locator(MultipleLocator(0.05))
        plt.legend(loc='upper right')
        plt.xlabel('Normalized Frequency (f/f_s)')
        plt.ylabel('Magnitude (dB)')
        plt.title(f'{config.ntaps}-tap FIR')
        axz.axhline(0, color='gray')
        p = f < config.f_pass
        for l in ax.get_lines()[:-2]:  # skip the axhline
            axz.plot(f[p], l.get_ydata()[p], color=l.get_color(), linestyle=l.get_linestyle())
        pb = [dB(x[p]) for x in (fir_f, H_f, H_f*fir_f)]
        axz.set_xlim(0, config.f_pass)
        axz.set_ylim(min(map(np.min, pb)) - 0.1, max(map(np.max, pb)) + 0.1)
        axz.set_title('passband')
        plt.savefig('plot.png', dpi=100)
        plt.close()

        ### OUTPUT RATE PLOT ###
        if config.decimation > 1:
            M = config.decimation
            d = f < 0.5/M
            fd = f[d]*M  # reindex 0...0.5/M to 0...0.5
            plt.figure(figsize=(10, 5))
            plt.plot(fd, dB(H_f[d]), label='H', color='C0', linestyle='-')
            plt.plot(fd, dB(H_a[d]), label='H alias', color='C0', linestyle='--')
            plt.plot(fd, dB(H_f[d]*fir_f[d]), label='H * FIR', color='C1', linestyle='-')
            plt.plot(fd, dB(H_a[d]*fir_f[d]), label='H alias * FIR', color='C1', linestyle='--')
            #plt.plot(fd, dB(H_f[d]*fir_q[d]), label=f'H * {config.bits} bit FIR', color='C5', linestyle='-')
            #plt.plot(fd, dB(H_a[d]*fir_q[d]), label=f'H alias * {config.bits} bit FIR', color='C5', linestyle='--')
            plt.axhline(config.attenuation, label=f'{config.attenuation}dB', color='gray', linestyle='--')
            plt.axvline(config.f_stop*M, color='gray', linestyle='--')
            plt.axvspan(0,                  config.f_pass*M,    color='gray', alpha=0.1, linewidth=0)
            plt.axvspan(config.f_trans_l*M, config.f_trans_r*M, color='gray', alpha=0.1, linewidth=0)
            plt.axvspan(config.f_stop*M,    0.5,                color='gray', alpha=0.1, linewidth=0)
            plt.ylim(-200, 20)
            plt.xlim(0, 0.5)
            plt.gca().xaxis.set_major_locator(MultipleLocator(0.05))
            plt.legend(loc='upper right')
            plt.xlabel('Normalized Frequency (f/f_s)')
            plt.ylabel('Magnitude (dB)')
            plt.title(f'{config.ntaps}-tap FIR')
            plt.savefig('plot_dec.png', dpi=100)
            plt.close()

if __name__ == "__main__":
    main()
