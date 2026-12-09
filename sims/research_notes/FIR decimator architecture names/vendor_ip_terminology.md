# Vendor / IP-core terminology for the "folded transposed polyphase decimator" (N/M multipliers, M coefficients each, accumulate-and-dump, partial-sum cascade)

Target structure (for reference): 64 taps, decimate-by-4, 16 identical chunks; x[n] broadcast to all chunks; each chunk = 1 multiplier with a counter-driven 4:1 coefficient mux (consecutive taps 4k..4k+3), 1 adder, 1 register whose feedback mux selects either itself (accumulate) or the previous chunk's register (hand-off at the phase boundary, chunk 0 takes 0); last chunk feeds the downsample-by-4. N/M = 16 multipliers at the input rate.

Note on method: PG149 was read from a full PDF copy (v7.2, dated November 18, 2015). Figure 3-12 was rendered to an image and read directly, because its labels do not survive text extraction. The AMD/Intel/MathWorks web pages were read through a summarising fetch tool. Quotes from those pages are what the tool returned and are marked as such where relevant.

## Q1. AMD/Xilinx: FIR Compiler (PG149) architectures, polyphase decimation, DSP mapping; Xilinx app notes and user guides

### Takeaway
PG149 names two "MAC architectures": **Systolic Multiply-Accumulate** (pipelined direct form) and **Transpose Multiply-Accumulate** (transposed direct form). Its "Transpose Multi-MAC Implementation" figure (Fig. 3-12) is the closest vendor drawing of the target structure. It shows time-shared DSP slices, each with a small coefficient memory, and a z^-1 partial-sum register chain. Each register has a mux that either feeds back (accumulate) or takes the previous stage's register. But the figure is drawn for single-rate oversampling, not decimation, and each MAC holds strided coefficients (a(j), a(M+j), a(2M+j)...), not consecutive ones. PG149 documents the decimator only as the abstract "M-to-1 Polyphase Decimating Filter" (commutator + M subfilters). It never says how a decimating Transpose configuration maps coefficients to DSP slices. The closest AMD document for a decimator built from N/M DSPs, each holding M coefficients, is AM004's "16-Tap 1:4 Decimator" (4 DSP58s). That design appears to be systolic/delayed-input, not broadcast-input.

### Cited Findings
**PG149, FIR Compiler v7.2 LogiCORE IP Product Guide (copy dated November 18, 2015)**
- Overview (p.5): "One or more time-shared multiply-accumulate (MAC) functional units are used to service the N sum-of-product calculations in the filter. The core automatically determines the minimum number of MAC engines required to meet user-specified throughput." — [PG149 v7.2, Nov 18 2015 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- Table 1-1 "Feature Support Matrix" (p.6) has two columns, "Systolic Multiply-Accumulate" and "Transpose Multiply-Accumulate". For Transpose: Number of Interleaved Channels = 1; Maximum Rate Change, single channel = 1024 (multiple channels N/A); Fractional Rate Support = No; Super Sample Rate = No. Systolic supports 1–1024 interleaved channels, fractional rate, and SSR. — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2); current online version of the same table: [PG149 Feature Support Matrix (docs.amd.com)](https://docs.amd.com/r/en-US/pg149-fir-compiler/Feature-Support-Matrix)
- Table 1-2 "Filter Configuration Support Matrix" lists "Polyphase Decimator", "Polyphase Interpolator", "Half-band Decimator", "Half-band Interpolator" as separate filter configurations. — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- "Notable Limitations" (p.7): "When selecting the Transpose Multiply-Accumulate architecture... Symmetry is not exploited. Multiple interleaved channels are not supported." — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- Chapter 3 > Core Features > Filter Architectures has the sub-headings "Multiply-Accumulate", "Systolic Multiply-Accumulate", "Transpose Multiply-Accumulate". Fig. 3-8 is "Single MAC Engine Block Diagram" (Data Storage + Coefficient Storage + one MAC). The text says the multiplier count = multiplies required ÷ "number of clocks available to process each input sample" (clocks rounded down, multipliers rounded up), "taking into account symmetrical and half-band coefficient structures and sample rate changes". If the coefficients do not divide evenly, they "are padded with zeros". "Two MAC architectures are available in the FIR Compiler: one that implements a Systolic filter structure and the other a Transpose filter structure" (pp.20–21). — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- "Systolic Multiply-Accumulate" (p.22): "Figure 3-9 shows the Systolic Multiply-Accumulate architecture implementing a pipelined Direct-Form filter." Fig. 3-10 = "Systolic Multi-MAC Implementation". "The structure also extends to exploit coefficient symmetry." — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- "Transpose Multiply-Accumulate" (pp.22–23): "Figure 3-11 shows the Transpose Multiply-Accumulate architecture implementing a Transposed Direct-Form filter." Fig. 3-12 = "Transpose Multi-MAC Implementation". "This structure offers a low latency implementation, and for some configurations can also offer extra resource savings over the Systolic structure. It does not require an accumulator and can use fewer data memory resources, although it does not exploit coefficient symmetry." — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- Fig. 3-12 content, read from the rendered page image (p.23):
  - x(n) enters a data-storage block of four "z^-M" delay sections. Its taps feed the MACs, labelled "M-1", "M-2", ..., "0".
  - Each MAC has a coefficient memory. The leftmost holds a(M-1), a(2M-1), a(3M-1), ..., a(N-1). The next holds a(1), a(M+1), a(2M-1)[sic], a(3M-1)[sic]; the second-column labels look mis-drawn in the original. The rightmost holds a(0), a(M), a(2M), a(3M).
  - Each MAC's adder feeds a z^-1 register. Between stages, a 2:1 mux selects either the previous stage's z^-1 output or the stage's own register output fed back. The first stage's register feeds back to its own adder. The last z^-1 gives y(n).
  - Each DSP therefore holds coefficients strided by M (interleaved / polyphase-style), not consecutive ones.
  - — [PG149 p.23 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- "Polyphase Decimator" (p.30): "Figure 3-26 shows the polyphase decimation filter option which implements the computationally efficient M-to-1 polyphase decimating filter." Equation 3-1 maps coefficients as h_i(r) = a(i + Mr). It continues: "The polyphase segments are accessed by delivering the input samples x(n) to their inputs using an input commutator which starts at the segment index i = M – 1 and decrements to index 0. After the commutator has executed one cycle and delivered M input samples to the filter, a single output is taken as the summation of the outputs from the polyphase segments." "...each of the polyphase segments is operating at the low output sample rate... and a total of N operations is performed per output point." No hardware mapping (systolic or transpose) is given for the decimator. — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- Fixed fractional-rate (P/Q) filters "are available for the Systolic Multiply-Accumulate architecture" only. — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- PG149's own worked example of splitting consecutive tap blocks across DSPs and summing partial results (section "Multiple Channel versus Parallel Datapaths", ~p.70–71): 8 taps in 2 clock cycles gives "4 DSP slices, where the filter processes the first 4 coefficients on the first clock cycle and the remaining 4 coefficients on the second clock cycle. The two partial products must be summed together, so an additional accumulator DSP slice is required." — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- Throughput/oversampling term used by PG149: "hardware oversampling rate" (Sample Frequency to Clock Frequency ratio). GUI section "Hardware Oversampling Specification"; Detailed Implementation tab parameter "Filter Architecture: ... Systolic Multiply-Accumulate and Transpose Multiply-Accumulate" (`filter_architecture` = `Systolic_Multiply_Accumulate` default). — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2); [PG149 Detailed Implementation Tab (docs.amd.com)](https://docs.amd.com/r/en-US/pg149-fir-compiler/Detailed-Implementation-Tab)
- System Generator / Model Composer FIR Compiler 7.2 block: the Transpose Multiply-Accumulate option cannot be selected if the coefficient vector is detected as symmetric. (Seen in a search-result summary only; page not opened.) — [UG1483 FIR Compiler 7.2](https://docs.amd.com/r/2022.2-English/ug1483-model-composer-sys-gen-user-guide/FIR-Compiler-7.2)

**AM004 Versal ACAP DSP Engine Architecture Manual (Rev 1.2.1, 2022-09-11, per fetched page)**
- Filter Designs section titles: "MACC FIR Filter", "Single Multiplier MACC FIR Filter", "Symmetric MACC FIR Filter", "Semi-Parallel FIR Filter" (sub-page "Three Multiplier Semi-Parallel FIR Filter"), "Parallel FIR Filter", "Systolic FIR Filter", "Symmetric Systolic FIR Filter", "Multichannel FIR Filter", "Multirate FIR Filter" (sub-pages "Interpolating", "Decimating"), "Floating Point FIR Filter", "Complex FIR Filter". — [AM004 Three-Multiplier Semi-Parallel FIR](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Three-Multiplier-Semi-Parallel-FIR-Filter)
- "Semi-Parallel FIR Filter": "A common filter implementation to exploit available clock cycles, while still achieving moderate to high sample rates is the semi-parallel FIR filter (also known as folded-hardware)." The three-multiplier example has "16 taps for each DSP and the overall number of taps in this design is 48", using one memory "to hold the coefficients and also the input data history values". — [AM004 Semi-Parallel FIR Filter](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Semi-Parallel-FIR-Filter); [AM004 Three-Multiplier Semi-Parallel](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Three-Multiplier-Semi-Parallel-FIR-Filter)
- "Decimating" (Fig. 1 "16-Tap 1:4 Decimator", as returned by the fetch tool):
  - "a 16-tap 4:1 decimator implemented using four parallel filters".
  - "The phases are related to the number of DSP58s and the number of coefficients is related to the memory depth (if RAM is used) or number of registers (SRL16)."
  - "The input signals to each DSP58 are delayed by (M + 1) clocks from the previous DSP58. Shift registers are used to achieve this delay."
  - "The 16-tap filter output is obtained at the fourth DSP58."
  - "The OPMODE must be changed dynamically to ensure functionality."
  - The word "polyphase" is not used in that section.
  - — [AM004 Decimating](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Decimating)

**UG073 XtremeDSP for Virtex-4 FPGAs User Guide (v2.7, 2008-05-15 per AMD landing page)**
- The landing page confirms the title, ID, and version. Body text could not be retrieved (the page is a JavaScript viewer). — [UG073 landing (docs.amd.com)](https://docs.amd.com/go/en-US/ug073)
- Chapter list from a third-party Scribd copy (unverified against the official PDF):
  - Ch.3 "MACC FIR Filters"
  - Ch.4 "Parallel FIR Filters"
  - Ch.5 "Semi-Parallel FIR Filters"
  - Ch.6 "Multichannel FIR Filters"
  - Ch.7 "Multirate Filters Using the DSP48" ("including interpolation and decimation implementation"), added in v2.0 (10/04/05).
  - — [UG073 (Scribd copy)](https://www.scribd.com/doc/278373931/ug073)

**Other Xilinx application notes found**
- XAPP219 (v1.2, October 25, 2001) "Transposed Form FIR Filters" (Virtex/Virtex-II/Spartan-II; marked "Product Obsolete/Under Obsolescence"). It is a single-rate, KCM-based transposed FIR ("Figure 3: Transposed Form FIR Filters Employing Cascaded Pipelined Adders"). It mentions decimation only in a receiver block diagram and contains no decimating transposed structure. — [XAPP219 (docs.amd.com PDF)](https://docs.amd.com/api/khub/documents/M_ZiEBD6iDbRYB2p0p5X0A/content)
- XAPP1018 (v1.0, October 22, 2007) "Designing Efficient Wireless Digital Up and Down Converters Leveraging CORE Generator and System Generator". It gives the DSP48 count estimate D = ceil(N·C·(1/L)·fs/fc), where fs is the output sample rate and L the interpolation rate (1 for decimators). This is the same "multiplies per output ÷ clocks per output" budget, so a decimator's DSP count scales with the output rate. — [XAPP1018 (docs.amd.com PDF)](https://docs.amd.com/api/khub/documents/9tJa2WMezXWi0U0azAJdig/content)

### Inferences
- The target structure is what you get when you fold PG149's "Polyphase Decimator" (Fig. 3-26) into its "Transpose Multiply-Accumulate" form. Write each polyphase branch E_i (coefficients h(i+Mr)) in transposed form. Because the input commutator activates only one branch per input sample, the M branches' tap-r multipliers can share one multiplier with a coefficient mux holding h(Mr+0..M-1). Those are the consecutive taps 4r..4r+3 of the target design. The branch registers and the final branch summation collapse into one accumulate/hand-off register per r. That gives N/M = 16 multipliers at the input rate. In AMD terms this would be a "Polyphase Decimator" built with the "Transpose Multiply-Accumulate" architecture at a hardware oversampling rate of 1 (clock = input sample rate). PG149 does not draw or name this mapping. (My derivation, not vendor text.)
- PG149 Fig. 3-12 has almost the same datapath: a time-shared multiplier with a coefficient memory, an adder, a z^-1 register, and an accumulate-or-take-previous mux. It differs in two ways:
  - The time-sharing comes from clock oversampling in a single-rate filter, so each MAC needs a data-storage delay line and holds strided coefficients.
  - In the target design the time-sharing comes from decimation, so x[n] can be broadcast with no data storage and each chunk holds consecutive coefficients.
  - The register/mux "partial-sum cascade" is the same idea in both. This is the best vendor figure to cite as "closely matching".
- Per PG149 Table 1-1, the Transpose architecture supports integer rate change (decimation up to 1024, single channel) but not fractional rates, interleaved multichannel, symmetry, or SSR. So a decimating Transpose FIR Compiler instance is a supported configuration even though its DSP mapping is undocumented.
- AM004's 16-tap 1:4 decimator uses N/M = 4 DSP58s, each holding M = 4 coefficients (memory depth), with dynamic OPMODE (presumably accumulate vs. cascade-in). That matches the target's resource count and accumulate-and-dump behaviour. But the input is delayed (M+1) clocks per DSP (systolic/delayed input), not broadcast, so it looks like the systolic dual of the target design. Whether its coefficients per DSP are consecutive or strided is not visible in text.

### Gaps
- PG149 does not explain how a decimating "Transpose Multiply-Accumulate" core assigns coefficients to DSP slices (consecutive vs strided, accumulate-and-dump vs commutated). A netlist/RTL inspection or a Xilinx forum answer would be needed. Only the 2015 copy of PG149 was read in full. The current online v7.2 revisions (docs.amd.com) were checked only for section titles, and later figure changes cannot be ruled out.
- The AM004 "Decimating" figure and equation are images. The coefficient-to-DSP assignment and OPMODE sequence were not verified.
- The UG073 Ch.7 "Multirate Filters Using the DSP48" body text could not be retrieved (JS viewer, no reachable PDF), and UG193 (Virtex-5 XtremeDSP Design Considerations) was not retrieved. It is unverified whether either describes a decimator with per-DSP accumulate-and-dump and partial-sum cascade. AM004's Decimating section is likely descended from UG073 Ch.7 (same "16-tap", "SRL16" wording style), but that is unconfirmed.
- No Xilinx white paper ("DSP: Designing for Optimal Results", etc.) was retrieved.

## Q2. Intel/Altera FIR II IP: time-sharing / multicycle / decimation architectures

### Takeaway
Intel/Altera documents the time-sharing at the level of a "TDM factor (or folding factor)" = clock rate / sample rate. For decimation it reportedly uses polyphase decomposition with a single engine "time-shared by the different phases". The internal datapath structure (systolic vs transposed, coefficient grouping) is not described. No Intel document found names anything like the target structure.

### Cited Findings
- FIR II IP Core User Guide UG-01072, version 2015.10.01 (Altera). The feature list "Exploiting maximal designs efficiency through hardware optimizations such as: Interpolation, Decimation, Symmetry, Decimation half-band, Time sharing". Section "FIR II IP Core Time-Division Multiplexing": "The FIR II IP core optimizes hardware utilization by using time-division multiplexing (TDM). The TDM factor (or folding factor) is the ratio of the clock rate to the sample rate. By clocking a FIR II IP core faster than the sample rate, you can reuse the same hardware." Parameter "Decimation Factor 1 to 128". — [UG-01072 2015.10.01 (PDF copy)](https://tobackhome.physics.tamu.edu/supercdms/work/softprojects/triggeractive/firmwareplan_approveddesign/ug_fir_compiler_ii.pdf)
- Same guide, Multichannel Operation: "If a decimating filter requires a smaller vector on the output, the data from individual filters is automatically time-division multiplexed onto the output vector." — [UG-01072 (PDF copy)](https://tobackhome.physics.tamu.edu/supercdms/work/softprojects/triggeractive/firmwareplan_approveddesign/ug_fir_compiler_ii.pdf)
- From search-result summaries only (the page now redirects to an Intel 404, so this is unverified verbatim): Intel doc ID 683208 (v17.1), "FIR Decimation Filters":
  - "Polyphase decomposition reduces the number of computations per cycle by ignoring the input data samples that are discarded during down sampling."
  - "The FIR II IP core implements decimation filters using a single engine that is time-shared by the different phases to optimize area."
  - A table gives K (clocks per output) and L (clocks an input is held) for "fully serial, multibit serial, fully parallel, and multicycle" architectures, with multicycle K = C·D, L = C. It recommends "parallel or multicycle variable structures" for higher throughput.
  - — [Intel 683208 v17.1 FIR Decimation Filters (now 404)](https://www.intel.com/content/www/us/en/docs/programmable/683208/17-1/fir-decimation-filters.html)
- Intel "Time-Division Multiplexing" page: Table 17 reportedly shows a 49-tap symmetric single-rate filter needing 25/13/7 multipliers at TDM factor 1/2/4 (search summary; not opened). — [Intel 683208 FIR II TDM](https://intel.com/content/www/us/en/docs/programmable/683208/current/fir-ii-ip-time-division-multiplexing.html)

### Inferences
- The "fully serial / multibit serial / fully parallel / multicycle variable" vocabulary and the K/L table look like holdovers from the legacy Altera "FIR Compiler" (v1, distributed-arithmetic era) documentation. They may not describe the DSP Builder-generated FIR II datapath. Treat them as legacy terminology.
- In Intel terms the target design would be a decimating FIR II with TDM factor 1 (clock = input rate), "time sharing" across polyphase phases. But Intel gives no structural name for it.

### Gaps
- The verbatim Intel decimation section and K/L table were not retrieved (dead link). AN 639 or any Altera multirate FIR application note was not found or checked. DSP Builder Advanced Blockset docs (which generate FIR II) were not checked.

## Q3. MathWorks HDL Coder / DSP HDL Toolbox: FIR Decimator architecture names

### Takeaway
MathWorks DSP HDL Toolbox's **FIR Decimator** block is the only vendor doc found that explicitly describes the target's resource profile. "Architecture 4 — Fully parallel polyphase interleaved filter bank (scalar)" has the decomposed polyphase coefficient sets "interleaved in time over a single subfilter" and uses FilterLength/DecimationFactor multipliers. Its filter-structure options are "Direct form systolic" (default, can be partly serial) and "Direct form transposed" (fully parallel only). The text does not say which structure Architecture 4 uses. Separately, HDL Coder's generic "Cascade serial" architecture shares the idea of per-partition accumulators cascading partial sums, but on single-rate filters with an oversampled clock.

### Cited Findings
- DSP HDL Toolbox "FIR Decimator" block (doc page as of R2026b, per the fetch):
  - "The FIR Decimator block implements a single-rate polyphase FIR decimation filter that is optimized for HDL code generation."
  - Filter structure parameter: "`Direct form systolic` (default) | `Direct form transposed`". Systolic: "This architecture provides a parallel or partly serial filter implementation" that "makes efficient use of Intel and Xilinx DSP blocks". Transposed: "This architecture is a fully parallel implementation that is suitable for FPGA and ASIC applications."
  - "The block then shares this filter between the polyphase subfilters by interleaving the subfilter coefficients in time."
  - — [MathWorks FIR Decimator (DSP HDL Toolbox)](https://www.mathworks.com/help/dsphdl/ref/firdecimator.html)
- Same page, Algorithms. "The block implements a polyphase filter bank where the filter coefficients are decomposed into DecimationFactor subfilters" (zero-padded if not divisible). Named architectures:
  - Arch. 1: "single-tap fully parallel systolic filter", one multiplier.
  - Arch. 2: "single fully serial filter", one multiplier.
  - Arch. 3: "partly serial polyphase bank", FilterLength/NumCycles multipliers.
  - Arch. 4: "Fully parallel polyphase interleaved filter bank (scalar)". Verbatim: "The diagram shows the polyphase filter bank with scalar input, DecimationFactor set to 4, and NumCycles set to 1. The four sets of decomposed coefficients are interleaved in time over a single subfilter. The output data sample is valid every four cycles. The filter uses FilterLength/DecimationFactor multipliers."
  - Arch. 5: vector input smaller than the decimation factor, InputSize × FilterLength/DecimationFactor multipliers.
  - Arch. 6: frame-based.
  - If symmetric optimisation is selected, the decomposed sets may not share symmetry, so "the architecture cannot share the subfilter. In this case, the filter uses architecture 3" (output may differ by 1 LSB).
  - Performance example: decimation factor 8 on Zynq XC7Z045, 5 DSP48s, 526 MHz.
  - — [MathWorks FIR Decimator](https://www.mathworks.com/help/dsphdl/ref/firdecimator.html)
- HDL Coder "HDL Filter Architectures" page:
  - "Fully parallel architecture uses a dedicated multiplier and adder for each filter tap." "Serial architectures reuse hardware resources in time" (properties `SerialPartition`, `ReuseAccum`).
  - Partly serial: "the filter taps are grouped into a number of serial partitions. The taps within each partition execute serially, but the partitions execute in parallel with respect to one another."
  - Cascade serial (partly serial + accumulator reuse): "the accumulated output of each partition is cascaded to the accumulator of the previous partition", so no final adder is needed, at the cost of one extra clock cycle.
  - "The AddPipelineRegisters parameter has no effect on a transposed filter implementation."
  - Frame-based input of M samples uses M parallel subfilters, each taking every Mth coefficient.
  - — [MathWorks HDL Filter Architectures](https://www.mathworks.com/help/hdlcoder/ug/configuring-hdl-filter-architectures.html)
- The DSP HDL FIR Decimator output does not match the DSP System Toolbox FIR Decimation block sample-for-sample. Prepending DecimationFactor−1 zeros aligns them (search-result summary). — [MathWorks FIR Decimator](https://www.mathworks.com/help/dsphdl/ref/firdecimator.html)

### Inferences
- "Fully parallel polyphase interleaved filter bank" (Architecture 4) matches the target design on multiplier count (N/M), coefficient muxing (M coefficient sets time-interleaved on one subfilter of length N/M), input rate = clock rate, and one valid output every M cycles. In the target, each subfilter "tap" r holds h(Mr..Mr+M-1), i.e. tap r of every polyphase branch, which is exactly what "interleaving the subfilter coefficients in time" produces. If generated with "Direct form transposed", it would be the target structure. With the default systolic structure, it would be the systolic dual (input delay line instead of broadcast). MathWorks does not state which structure the Architecture 4 figure depicts.
- MathWorks' "cascade serial" is the closest named generic architecture to "accumulate per group, then hand the partial sum to the neighbour". But it applies to single-rate serial filters (clock > sample rate), and the cascade runs toward the first partition.

### Gaps
- The Architecture 4 diagram (image) was not inspected, so systolic vs transposed is unconfirmed. Also unverified: whether "Direct form transposed" + NumCycles=1 + scalar input produces Architecture 4 or a plain polyphase bank. The legacy HDL Filter Coder "FIR polyphase decimator" serial-architecture support table (fully serial / partly serial / cascade serial / DA) was not retrieved; the hdlfilter multirate page returned 404.

## Q4. Lattice, Microchip, Analog Devices, TI and others

### Takeaway
Not researched to a citable standard within the tool budget. No findings.

### Cited Findings
- None retrieved.

### Inferences
- None.

### Gaps
- Not checked: Lattice FIR Filter IP user guide (decimation/"multi-cycle" options), Microchip/Microsemi CoreFIR / PolarFire FIR IP, ADI (AD9361 Rx FIR decimator, AD9081/AD9082 programmable FIR), TI GC4016/GC5016 datasheets. Whether any of them draws or names this hardware structure remains open.

## Q5. How vendors distinguish this from standard polyphase decimators and from single-MAC / multi-MAC architectures (cross-vendor terminology)

### Takeaway
No vendor found uses a dedicated name for "transposed FIR with each multiplier time-shared over M consecutive taps, accumulate-and-dump, partial-sum cascade". Vendors split the description along two separate axes:
- **filter type / rate change**: "Polyphase Decimator" (AMD), "Decimation" with "Decimation Factor" (Intel), "polyphase FIR decimation filter" (MathWorks).
- **datapath architecture**: "Systolic Multiply-Accumulate" vs "Transpose Multiply-Accumulate" with single-MAC/multi-MAC (AMD); "Direct form systolic" vs "Direct form transposed" and fully parallel / partly serial / fully serial / cascade serial (MathWorks); TDM / folding factor (Intel); MACC / semi-parallel ("folded-hardware") / parallel / systolic (AMD DSP user guides).
The target is the intersection "polyphase decimator × transpose MAC × clock = input rate". Its closest named descriptions are MathWorks "Fully parallel polyphase interleaved filter bank" and AMD PG149 "Transpose Multi-MAC Implementation".

### Cited Findings
- AMD separates filter configuration (Table 1-2: "Polyphase Decimator", etc.) from filter architecture (Table 1-1 and Detailed Implementation tab: "Systolic Multiply-Accumulate" / "Transpose Multiply-Accumulate"). The DSP count is set by the "hardware oversampling rate". — [PG149 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- AMD's conceptual polyphase decimator is a commutator feeding M subfilters h_i(r)=a(i+Mr) at the output rate, with outputs summed. — [PG149 p.30 (PDF copy)](https://confluence.slac.stanford.edu/download/attachments/244915075/pg149-fir-compiler.pdf?api=v2)
- AMD DSP-engine guides name "MACC FIR" (single multiplier), "Semi-Parallel FIR Filter (also known as folded-hardware)", "Parallel FIR", "Systolic FIR", and "Multirate FIR Filter > Decimating" as separate design families. — [AM004 Semi-Parallel FIR](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Semi-Parallel-FIR-Filter); [AM004 Decimating](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Decimating)
- MathWorks separates "Filter structure" (systolic/transposed) from serialisation ("Minimum number of cycles between valid input samples" / NumCycles → fully parallel, partly serial, fully serial) and enumerates the resulting polyphase decimator architectures 1–6. — [MathWorks FIR Decimator](https://www.mathworks.com/help/dsphdl/ref/firdecimator.html)
- Intel uses "TDM factor (or folding factor)" and "time sharing" as the resource-sharing concept. — [UG-01072 (PDF copy)](https://tobackhome.physics.tamu.edu/supercdms/work/softprojects/triggeractive/firmwareplan_approveddesign/ug_fir_compiler_ii.pdf)

### Inferences
- Suggested descriptive vocabulary that stays consistent with the vendor docs:
  - "polyphase decimator, transpose multiply-accumulate architecture, one MAC per polyphase tap index (N/M MACs), coefficients time-interleaved across phases"
  - or "folded (time-multiplexed) transposed polyphase decimator"
  - and, in MathWorks wording, "fully parallel polyphase interleaved filter bank, direct form transposed".
- What distinguishes it:
  - From a standard (unfolded) polyphase decimator: N/M multipliers at the input rate instead of N multipliers at the output rate, and no commutator. The phase selection moves into the coefficient mux.
  - From single-MAC (AMD Fig. 3-8 / AM004 "MACC FIR" / MathWorks "fully serial"): there are N/M MACs, not one, and no data-history memory is needed.
  - From AMD's single-rate "Transpose Multi-MAC" (Fig. 3-12) and MathWorks "partly serial / cascade serial": the folding factor comes from the decimation ratio, not from clock oversampling. So the input is broadcast with no data storage, and each MAC's coefficients are consecutive taps rather than strided by the number of MACs.
  - These distinctions are my synthesis; no vendor states them in these words.

### Gaps
- No vendor document found that uses phrases such as "transposed polyphase decimator", "accumulate-and-dump FIR", or "partial-sum cascade decimator" for this structure. Absence in the sources checked is not proof that no such document exists, especially for UG073 Ch.7, UG193, Lattice/Microchip, and ADI/TI, which were not read.
