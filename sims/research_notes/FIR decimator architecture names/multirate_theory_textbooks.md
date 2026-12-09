# Multirate-DSP theory and textbook literature: the "16 chunks x (1 MAC + 1 accumulator register), consecutive taps per chunk, partial sum handed down the chain" FIR decimator (N=64, M=4)

Notation used throughout: N = 64 taps, M = 4 (decimation factor), K = N/M = 16 chunks. Polyphase coefficient matrix (Type 1): e_p[k] = h[Mk + p], p = 0..M-1 (row = polyphase arm), k = 0..K-1 (column = low-rate tap index).

## Q1. What is the structure called, and how is it derived (polyphase / transposition / noble identities)?

### Takeaway
The closest textbook name is fred harris's **"partial sum accumulator: the dual form"** of the polyphase down-sampler (harris 2004, Sec. 5.1.1, Figs. 5.10-5.12). Its "minimum-resource" variant time-shares one multiplier per register and commutates the weights, which is exactly the chunk structure. In Vaidyanathan / Crochiere-Rabiner terms it is **the Type-1 polyphase decimator with every polyphase sub-filter E_p(z) in transposed direct form.** Because the M sub-filter outputs are summed, the M transposed delay chains collapse into one shared low-rate partial-sum chain of K registers. The M multipliers at each chain position are then time-multiplexed over the M input phases, which replaces the input commutator. Grouping consecutive taps per multiplier is **not** a departure from Type-1 polyphase. Chunk k holds **column k** of the polyphase matrix, {e_0[k], ..., e_{M-1}[k]} = {h[Mk], ..., h[Mk+M-1]}, and a column is exactly a run of M consecutive taps. The usual polyphase picture slices the same matrix by rows (arms).

### Cited Findings
- fred harris's *Multirate Signal Processing for Communication Systems* (Prentice Hall, 2004) has a section **5.1.1 "Partial Sum Accumulator: The Dual Form"** inside Sec. 5.1 "Filtering with Large Ratio of Sample Rate to Bandwidth" (Ch. 5 "Systems That Use Resampling Filters"). The figures in this section are: Fig. 5.9 "Standard Three-stage, Three-MAC, Polyphase Down-sampling Filter"; **Fig. 5.10 "Dual Form Three-stage Polyphase Down-sampling Filter"**; **Fig. 5.11 "Shared Registers of Three-stage, Multiplier-accumulator, Polyphase Down-sampling Filter"**; **Fig. 5.12 "Minimum Resource Version of Three-stage Polyphase Down-sampling Filter"**. The up-sampler duals are Figs. 5.7 and 5.8. — [harris 2004 (unofficial OCR copy, pdfcoffee)](https://pdfcoffee.com/fredric-j-harris-multirate-signal-processing-for-communication-systems-pdf-free.html)
- harris on the dual form: "In the partial sum accumulator, the registers contain the sum of products". This is in contrast to "the tapped delay line model, [where] the registers contain input data samples". Also: "The products are formed between each input sample and all filter coefficients" and "The products are accumulated over successive inputs and then shifted towards the filter output port". The text calls this "the partial sum accumulator form", an alternate FIR implementation, and derives it by applying to the down-sampler the "sequence of transformations just applied to the up-sampling filter", noting that "the tasks of up sampling and down sampling are dual processes". — [harris 2004 (OCR copy)](https://pdfcoffee.com/fredric-j-harris-multirate-signal-processing-for-communication-systems-pdf-free.html)
- harris on the figures. Fig. 5.10: the sum at the combined filter output "is in fact performed in the same accumulator". Fig. 5.11: "We can save memory by combining the outputs of the separate accumulators as a single accumulator". Fig. 5.12: "Rather than use three multiplier sets we can time share one set of multipliers". Up-sampler Fig. 5.8: "Rather than use three MACs, we can time share one MAC and commutate filter weights". Approximate pages are pp. 111-116, taken from OCR running headers. — [harris 2004 (OCR copy)](https://pdfcoffee.com/fredric-j-harris-multirate-signal-processing-for-communication-systems-pdf-free.html)
- harris's worked example in Sec. 5.1: a 350-tap low-pass filter partitioned into a 50-to-1 polyphase down-sampler (Fig. 5.3). Coefficients are loaded "by successive columns" of length 50. The partial-sum form needs "only ... 7 storage registers for data storage as opposed to the 350 registers required in the direct form", and "only one arm of the polyphase filter is engaged at any one time". — [harris 2004 (OCR copy)](https://pdfcoffee.com/fredric-j-harris-multirate-signal-processing-for-communication-systems-pdf-free.html)
- Vaidyanathan (Proc. IEEE tutorial 1990) defines the **Type 1** polyphase decomposition H(z) = sum_k z^{-k} E_k(z^M) (eq. 10) and the **Type 2** decomposition H(z) = sum_k z^{-(M-1-k)} R_k(z^M) (eq. 13), with "R_k(z) = E_{M-1-k}(z), which is just a renumbering of the components". The Type-1 form corresponds to the counterclockwise commutator and Type-2 to the clockwise one. — [Vaidyanathan, Proc. IEEE 78(1), Jan 1990 (author PDF)](http://www.systems.caltech.edu/dsp/ppv/papers/ProcIEEEmultirateTUTExtra.pdf)
- Vaidyanathan's efficient decimation filter is Fig. 15. Fig. 15(a) redraws the decimation filter in polyphase form, and Fig. 15(b) uses the first noble identity (Fig. 9) to move the decimator ahead of the E_k. The building blocks are then "receiving the samples at half the rate", and "for general M ... the computational saving is M-fold". The noble identities themselves are Fig. 9(a)-(d). — [Vaidyanathan 1990 (author PDF)](http://www.systems.caltech.edu/dsp/ppv/papers/ProcIEEEmultirateTUTExtra.pdf)
- Crochiere & Rabiner (Proc. IEEE 1981), Sec. III-B "Direct Form FIR Structures for Integer Changes in Sampling Rates":
  - The efficient decimator is the **direct form** with the compressor commuted past the gains (Fig. 10(c), "Generation of an efficient direct form structure of an M to 1 decimator"; symmetric version Fig. 12).
  - The efficient interpolator uses the **transposed** direct form (Fig. 7; Fig. 13), because one cannot commute "the 1 to L sampling rate expander with a series of unit delays".
  - Fig. 13(c) can alternatively be derived "by a direct transposition of the network of Fig. 10(c)".
  - Transposition preserves the number of multipliers and their rates.
  - The paper shows **no** efficient transposed-direct-form decimator figure. — [Crochiere & Rabiner 1981 (scanned PDF)](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- Crochiere & Rabiner 1981, Sec. III-C:
  - The polyphase decimator (Fig. 17) is obtained "by transposing the structure of the polyphase 1 to L interpolator of Fig. 14(b)".
  - Its sub-filters "can be implemented by any of the conventional structures", with p_p(n) = h(nM+p) (eq. 60).
  - Commutator model: Fig. 19.
  - They warn that an "alternate formulation ... such that the commutators have clockwise rotations" exists and that "Both formulations have been used in the literature and they should not be confused". This is the Type-1 vs. Type-2 ambiguity. — [Crochiere & Rabiner 1981](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- Carini's lecture slides (Univ. Trieste) describe a "transposed polyphase realization" in which the transposed structure is expressed through a reversed set of polyphase components (Type-2). This comes from a search snippet; the slides were not opened. — [Carini, Multirate DSP slides](https://moodle2.units.it/pluginfile.php/714508/mod_folder/content/0/Slides%2012%20Multirate%20Digital%20Signal%20Processing.pdf?forcedownload=1)

### Derivation (my own; checked numerically, see Inferences)
Start from the decimated output y[m] = sum_{n=0}^{N-1} h[n] x[Mm - n]. Write n = Mk + p with k = 0..K-1 and p = 0..M-1:

  y[m] = sum_k sum_p h[Mk+p] x[M(m-k) - p] = sum_k sum_p e_p[k] x_p[m-k],  where x_p[m] = x[Mm - p].

There are two loop orders over the same double sum.

**(A) Sum over k inside: standard Type-1 polyphase / commutator.**
- y = sum_p E_p(z) X_p(z). Each arm is a K-tap low-rate FIR fed by one commutator phase.
- This follows from H(z) = sum_p z^{-p} E_p(z^M) plus the first noble identity ("↓M then E_p(z)" = "E_p(z^M) then ↓M").

**(B) Sum over p inside: the chunk structure.**
- Equivalently, use the block decomposition H(z) = sum_k z^{-Mk} G_k(z), where G_k(z) = sum_p h[Mk+p] z^{-p} = sum_p e_p[k] z^{-p} is the length-M block of consecutive taps.
- Apply the noble identity to the pure delay only: ↓M ∘ z^{-Mk} = z^{-k} ∘ ↓M. This gives Y(z) = sum_k z^{-k} V_k(z), with v_k[m] = (↓M)(G_k x)[m] = sum_{p=0}^{M-1} h[Mk+p] x[Mm-p].
- **v_k[m] is a length-M inner product computed once per M inputs.** In hardware it is a single multiplier with an M-entry coefficient mux plus an accumulate-and-dump register (a weighted integrate-and-dump).
- The outer sum sum_k z^{-k} v_k is a **low-rate transposed-direct-form chain**: each stage adds its v_k to the previous stage's delayed partial sum.
- In the chunk circuit, **the accumulator register serves both roles**. Within a block of M inputs it accumulates v_k. At the phase boundary it loads the upstream chunk's finished partial sum and so acts as the one low-rate z^{-1} of the transposed chain.
- The handoff mux makes this possible: the boundary "load previous chunk's sum instead of own sum" both clears the accumulation and shifts the chain.

**(B) from (A): transposition and merging.**
- Implement each low-rate arm E_p(z) of (A) in transposed direct form: input x_p broadcast to K multipliers e_p[0..K-1], with a K-register partial-sum chain.
- The M arms' outputs are added, and all M chains have identical delay topology. The M chains can therefore be merged into one chain whose stage-k adder receives sum_p e_p[k] x_p[m].
- The x_p[m] for p = M-1, ..., 0 arrive one after another at the input rate, i.e. the commutator's sequence. So the M parallel multipliers at stage k can be replaced by one multiplier whose coefficient steps through e_{M-1}[k], ..., e_0[k] (= h[Mk+M-1], ..., h[Mk]) and whose products are accumulated over the block.
- This is precisely harris's progression Fig. 5.10 → 5.11 (shared registers/accumulator) → 5.12 (time-share one multiplier set, commutate weights).

**Is it "Type 2"?**
- Not in substance. Type-2 (R_k = E_{M-1-k}) is a renumbering of the arms / commutator direction (Vaidyanathan eq. 13; C&R's clockwise vs counter-clockwise warning).
- The chunk structure contains the Type-1 (or Type-2) arms. It differs only in how the polyphase matrix is mapped to hardware: one multiplier per column instead of one sub-filter per row.
- The descending coefficient order within a block (h[Mk+M-1] first, h[Mk] last) is what one sees when the arms are indexed Type-2 style. That is a labelling convention, not a different structure.

### Inferences
- **Numerical check.** I simulated the chunk structure in numpy (N=64, M=4, K=16) and compared it to a full-rate convolution decimated by M (keeping the full-rate output at the input phase where the hand-off happens). Max error: 7e-15. Script: /tmp/claude-1000/s/378889417333/scratchpad/chk/sim.py (scratchpad, may be cleared).
- **Tap mapping that makes it correct.** The first chunk in the chain (the one that loads 0) must hold the **highest** block, taps h[60..63]. The last chunk (driving ↓4) holds h[0..3]. Within each 4-sample block the coefficient mux must step h[Mk+3], h[Mk+2], h[Mk+1], h[Mk]. The output is aligned with the last sample of each block.
  - This mirrors the ordinary transposed direct-form FIR, where the input end of the register chain carries h[N-1].
  - If the simulator design maps chunk 0 to taps 0..3, the impulse response is block-reversed. For a symmetric linear-phase h this is harmless only if the within-block order is also reversed consistently.
- **Match to harris's 350-tap example.** 350 taps / 50 = 7 registers is the same K = N/M count as 64 / 4 = 16 registers. Loading coefficients "by successive columns" of the 50 x 7 polyphase matrix puts consecutive taps h[50k..50k+49] into register/multiplier k. That is the same consecutive-tap grouping as the chunk structure.
  - The OCR excerpt did not state this explicitly; the fetch tool's own reading was the opposite ("interleaved"), so this is my inference and needs checking against the figure.
- **Cost.** The structure is multiplication-rate-optimal: K multipliers, each doing one multiply per input sample, gives N/M multiplies per input = N per output. Only K = N/M registers are needed and no input delay line. Under the hardware-oriented names "multiply-accumulate"/"partial-sum" decimators it is the standard minimum-register decimation FIR.

### Gaps
- harris Figs. 5.10-5.12 were seen only as captions and OCR fragments from an unofficial copy. I could not view the drawings to confirm consecutive-tap grouping per MAC. The meaning of "three-stage" in the captions (three polyphase arms, i.e. M=3, vs. three cascaded filters) is unverified.
- harris 2nd ed. (River Publishers, 2021) section/figure numbering was not checked. It may differ.

## Q2. Is it the transpose/dual of a polyphase interpolator? What do Crochiere & Rabiner show (figure numbers)?

### Takeaway
Yes. Transposing the chunk decimator gives the **minimum-resource polyphase interpolator**: a K-register low-rate tapped delay line in which each tap drives one multiplier with commutated weights h[Mk+p], the K products are summed, and the result is output at the high rate. That is harris Figs. 5.7/5.8, the up-sampler whose dual is Figs. 5.10-5.12. In Crochiere & Rabiner (1981), the efficient decimator is presented in direct form (Fig. 10c) and the efficient interpolator in transposed form (Fig. 13c). They obtain the polyphase decimator (Fig. 17) by transposing the polyphase interpolator (Fig. 14b), but **they do not draw the chunk structure**. The 1983 book's figure numbers could not be verified.

### Cited Findings
- C&R 1981: "the transpose of a sampling rate compressor is a sampling rate expander and the transpose of a sampling rate expander is a sampling rate compressor" (Fig. 8). Transposing an L/M converter gives an M/L converter (Fig. 9). Decimator and interpolator are duals. — [Crochiere & Rabiner 1981](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- C&R 1981 figures relevant here:
  - Fig. 6: direct form FIR.
  - Fig. 7: "Transposed direct form structure for an FIR filter".
  - Fig. 10: "Generation of an efficient direct form structure of an M to 1 decimator".
  - Fig. 12: symmetric direct-form decimator.
  - Fig. 13: interpolator via transposed direct form.
  - Fig. 14: "Polyphase structures for a 1 to L interpolator".
  - Fig. 17: "Polyphase structure for an M to 1 decimator".
  - Fig. 18: commutator model of the 1-to-L polyphase interpolator.
  - Fig. 19: "Commutator model for the M to 1 polyphase decimator".
  - Fig. 22: "Efficient structure for realizing an L/M sampling rate converter".
  - Fig. 23: program structure for Fig. 22. — [Crochiere & Rabiner 1981](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- C&R 1981 Sec. III-D, "FIR Structures with Time-Varying Coefficients for Interpolation/Decimation by a Factor of L/M":
  - The structure has a Q-sample shift register at the input rate, "a direct form FIR structure with time-varying coefficients ... at the output sampling rate", and "hold-and-sample" boxes.
  - In the block program, the Q state samples "are multiplied respectively with Q coefficients from one of the coefficient sets g_m(n') and the products are accumulated".
  - This is a direct-form (input-delay-line) time-varying structure, not the partial-sum chain. — [Crochiere & Rabiner 1981](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- Vaidyanathan 1990 notes that C&R's time-varying-coefficient structure ([3, p. 311]) achieves maximal efficiency for L/M conversion and re-derives it with z-domain polyphase reasoning (Fig. 18). — [Vaidyanathan 1990](http://www.systems.caltech.edu/dsp/ppv/papers/ProcIEEEmultirateTUTExtra.pdf)
- harris: Fig. 5.7 implements the up-sampler "with a single register set that is accessed by the three sets of MACs". Fig. 5.8 time-shares "one MAC and commutate[s] filter weights". The down-sampler is the dual. — [harris 2004 (OCR copy)](https://pdfcoffee.com/fredric-j-harris-multirate-signal-processing-for-communication-systems-pdf-free.html)
- C&R's 1983 book (Ch. 3, Sec. 3.3.1) covers direct and transposed direct-form FIR structures for integer-ratio decimators/interpolators. A snippet mentions realizing the decimator filter with a transposed direct-form structure, but the figure number was cut off. Nearby figures are Fig. 3.21 (symmetric direct-form decimator) and a transposed structure around Fig. 3.29. This information comes from a search-engine summary only and is **unverified**. — [search result referencing C&R 1983 (domain now a parked page)](https://idoc.pub/documents/multirate-digital-signal-processing-crochiere-rabiner-on2323o79pl0)

### Inferences
- **The transpose, element by element.** Under transposition the input broadcast becomes a summing node, and the chain of K accumulator registers becomes a K-register low-rate tapped delay line. Each per-chunk accumulate-and-dump (sum over M phases then ↓M) becomes ↑M followed by a zero-order hold over M phases. The result is the commutated-coefficient polyphase interpolator (harris Fig. 5.8 / C&R Fig. 14 with one MAC per delay-line tap).
- **What C&R's figures cover.**
  - C&R's "efficient transposed-direct-form" structure is for the **interpolator** (Fig. 13c).
  - A transposed direct-form decimator with M-fold delays cannot be made efficient by commuting the ↓M alone. The ↓M sits after the final adder and cannot pass through the adders that mix different tap delays. That is why C&R use direct form for decimators.
  - The chunk structure gets around this by recognising that ↓M only needs v_k once per block, so the input-rate adds within a block become accumulation.
  - Formally, the chunk structure is the transpose of the commutated-coefficient polyphase interpolator: one shared low-rate delay line with one time-shared MAC per tap (harris Fig. 5.8).
- Sec. III-D's time-varying-coefficient structure (Figs. 22-23) is the direct-form ancestor. Its transpose for integer M with the partial-sum chain is the chunk structure.

### Gaps
- No access to the C&R 1983 book text; exact Ch. 3 figure numbers for any "transposed direct-form decimator" are unverified.
- Not checked: whether C&R 1983 Sec. 3.3 includes a partial-sum ("accumulate-and-dump") decimator drawing.

## Q3. What do other textbooks (Vaidyanathan 1993, Bellanger, Fliege, Lyons, Mitra) call it?

### Takeaway
None of these could be verified to name or draw the chunk structure. Vaidyanathan's 1993 book (Sec. 4.3, pp. 120-133) covers polyphase decimation/interpolation filters with Type-1/Type-2 decompositions and noble identities. The chunk structure is derivable there (polyphase + transposed sub-filters), but I found no evidence that it is drawn as such. harris's "partial sum accumulator / dual form" is the only textbook name I could confirm.

### Cited Findings
- Vaidyanathan, *Multirate Systems and Filter Banks* (Prentice Hall, 1993): polyphase implementations of decimation and interpolation filters are in Sec. 4.3, pp. 120-133. This is per a patent citation; the book itself was not seen. — [US7680869B2 (Google Patents)](https://patents.google.com/patent/US7680869B2/en)
- MathWorks' FIR Decimation block describes a polyphase implementation in which "an output accumulator ... accumulates the processed samples from each polyphase branch until the switch returns to branch 0". It also offers "Direct form" or "Direct form transposed" sub-filter structure. This is vendor documentation, cited only as corroboration of the "transposed polyphase + output accumulator" terminology. — [MathWorks FIR Decimation](https://www.mathworks.com/help/dsp/ref/firdecimation.html)
- A paper on MCM in polyphase filters has a Fig. 4 titled as a polyphase decimator "based on direct and transposed direct form FIR filters". It notes that for decimators the relative merits of direct vs transposed sub-filters are opposite to those for interpolators. Seen via search snippet only. — [ResearchGate: Implementation of Polyphase Decomposed FIR Filters ... MCM](https://www.researchgate.net/publication/221236696_Implementation_of_Polyphase_Decomposed_FIR_Filters_for_Interpolation_and_Decimation_Using_Multiple_Constant_Multiplication_Techniques)

### Inferences
- When the sub-filters are in transposed form, the literature most often says "polyphase decimator with transposed(-form) sub-filters" or "transposed polyphase decimator". harris's terms are "partial sum accumulator / dual form" and "minimum resource polyphase down-sampler". Hardware literature says "MAC-based"/"time-multiplexed" decimator. The textbooks use no unique standard name.

### Gaps
- No verified content from:
  - Bellanger, *Digital Processing of Signals* (multirate chapter)
  - Fliege, *Multirate Digital Signal Processing* (Wiley 1994)
  - Lyons, *Understanding DSP* (Ch. 10)
  - Mitra, *Digital Signal Processing: A Computer-Based Approach* (Ch. 13/14 "computationally efficient decimators and interpolators")
- My recollection (unverified) is that Mitra and Vaidyanathan draw the efficient decimator in direct form / Type-1 polyphase and the interpolator in transposed form, following C&R. Any exercise on "transposed-form decimator" in those books is unconfirmed.
- No dsp.stackexchange thread specifically naming this structure was found.

## Q4. Classic papers (C&R 1981, Bellanger et al. 1976, Hogenauer 1981) and "accumulate-and-dump" decimators; exact citations

### Takeaway
C&R 1981 and Vaidyanathan 1990 supply the theory: transposition/duality, polyphase decomposition, noble identities, and time-varying coefficient structures. Bellanger et al. 1976 originated the "polyphase network" term. Hogenauer's CIC is related only by analogy: the per-chunk accumulate-and-dump is a coefficient-weighted integrate-and-dump. I found no classic paper that names the chunk structure. In patents and hardware notes the per-polyphase-position partial sum "can be implemented by a single MAC", but those are outside the theory scope.

### Cited Findings
- C&R 1981 credits polyphase networks ("sometimes referred to as N path networks") to refs [22], [23]. [23] is the Bellanger et al. line of work, which C&R note is useful for filter banks. — [Crochiere & Rabiner 1981](https://firmware-developments.com/WEB/DOC/REF/SRC%20CROCHIERE%2001456237.pdf)
- Vaidyanathan 1990 attributes the polyphase/DFT uniform filter bank (Fig. 20) to "Bellanger et al." — [Vaidyanathan 1990](http://www.systems.caltech.edu/dsp/ppv/papers/ProcIEEEmultirateTUTExtra.pdf)
- A US patent on transpose-form polyphase decimation computes the output "by sequentially accumulating the coefficient scaled inputs of each the poly-phase filters and storing each of the partial sums using a delay element". Input samples need not be stored in delay elements. Another patent states that "since each partial sum is calculated at a period of M samples ... the partial sum can be implemented by a single MAC". These are search-snippet summaries; the PDFs are image-only and could not be read. — [US 6260053 "Efficient and scalable FIR filter architecture for decimation"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6260053); [US 10050606 "Decimation FIR filters and methods"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10050606)
- A hardware co-design project describes polyphase decimators as "a transposed FIR with every tap time-shared d times": "ceil(k / d) multiply-accumulators per term", "the partial sums move down the chain once per period", "One input per cycle, no delay line". It cites no textbook name. — [ex_hdl (GitHub)](https://github.com/marcnnn/ex_hdl)

### Citations (bibliographic details)
Items marked † are from my own knowledge and were not re-verified in this session.
- R. E. Crochiere, L. R. Rabiner, "Interpolation and decimation of digital signals—A tutorial review," *Proc. IEEE*, vol. 69, no. 3, pp. 300-331, Mar. 1981. Vol/no/date verified from the scan headers. DOI 10.1109/PROC.1981.11969 †.
- R. E. Crochiere, L. R. Rabiner, *Multirate Digital Signal Processing*, Prentice Hall, 1983, ISBN 0-13-605162-6 †. Ch. 3 "Structures and network theory for multirate digital systems", Sec. 3.3 † (Sec. 3.3.1 per search snippet).
- P. P. Vaidyanathan, "Multirate digital filters, filter banks, polyphase networks, and applications: a tutorial," *Proc. IEEE*, vol. 78, no. 1, pp. 56-93, Jan. 1990. Vol/no/date and start page 56 verified from the PDF. DOI 10.1109/5.52200 †. Relevant figures: Fig. 9 (noble identities), Fig. 14 (direct FIR decimation), Fig. 15 (polyphase decimation filter), Fig. 16 (polyphase interpolation filter); eqs. (10), (13) Type 1/2.
- P. P. Vaidyanathan, *Multirate Systems and Filter Banks*, Prentice Hall, 1993, ISBN 0-13-605718-7 †. Sec. 4.3, pp. 120-133 (per patent citation).
- f. j. harris, *Multirate Signal Processing for Communication Systems*, Prentice Hall PTR, 2004, ISBN 0-13-146511-2 †. Sec. 5.1.1, Figs. 5.7-5.12 (verified via OCR copy). 2nd ed., River Publishers, 2021 † (numbering unverified).
- M. G. Bellanger, G. Bonnerot, M. Coudreuse, "Digital filtering by polyphase network: Application to sample-rate alteration and filter banks," *IEEE Trans. ASSP*, vol. 24, no. 2, pp. 109-114, Apr. 1976, DOI 10.1109/TASSP.1976.1162788 †.
- E. B. Hogenauer, "An economical class of digital filters for decimation and interpolation," *IEEE Trans. ASSP*, vol. 29, no. 2, pp. 155-162, Apr. 1981, DOI 10.1109/TASSP.1981.1163535 †.
- N. J. Fliege, *Multirate Digital Signal Processing: Multirate Systems, Filter Banks, Wavelets*, Wiley, 1994, ISBN 0-471-93976-5 †.

### Inferences
- **Hogenauer/CIC relevance.**
  - A CIC decimator's integrator + ↓M + comb, at order 1 with a dump instead of a comb, is a boxcar integrate-and-dump.
  - Each chunk is the coefficient-weighted generalisation: a length-M FIR block G_k followed by ↓M, computed as accumulate-and-dump.
  - The chunk chain is therefore a sum of K delayed, weighted integrate-and-dump outputs. The z^{-Mk} → z^{-k} noble-identity step is the same move CIC uses to put the comb at the low rate.
  - The analogy is useful but CIC is not the same structure: CIC has no multipliers and its recursion sits at the high rate.

### Gaps
- DOIs and ISBNs marked † were not confirmed online in this session.
- No primary classic paper that explicitly calls this an "accumulate-and-dump FIR decimator" was found.
