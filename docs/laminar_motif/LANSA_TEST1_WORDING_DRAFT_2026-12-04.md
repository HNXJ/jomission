# Draft: Test 1 wording for the LANSA manuscript (for Hamm's review, 2026-12-04)

Status: APPLIED 2026-12-04. Hamm approved Sites A-F with refinements: Site B's final inference cut; "null baseline"
replaces "floor"; the rhythm-tail inference removed from Results and Discussion (Site C); Site E states that z is
in null-SD units, not between-seed spread; Site G left out and the abstract restored to the 271-word owner cap (270).
The text below is the pre-approval draft; the applied wording is in the .tex files. Closes checklist d-016, d-017, d-031 and, through d-016, d-002 once
Hamm accepts or edits it. Numbers come from `results/lansa_nulls/poisson/summary.json` and the per-run JSON (receipt
`docs/receipts/null_poisson_2026-12-04.md`); every value below is copied or rounded from them, rounding stated.

Run mapping (checked against the manuscript): the Results "reference column, seeds 1--3" is T8 `t8_ref` s1--3
(r_ab 0.839, 0.857, 0.827; mid-depth gamma 0.258, 0.264, 0.231; crossing on s1 and s3). The weight runs are
`e2x_weeM1p68_wesS0p5_wesM0p5` (r_gm 0.643, "E→E 1.68-fold, E→SST halved in S and M"), `..._wpeM1p25` (PV→E 1.25)
and `..._wpeM1p5_wepM1p5` (PV→E 1.5 with E→PV 1.5). The PV→E 1.5 run alone (r_gm 0.50) is not among the 21.

## Site A — results.tex:97--98 (d-016, the 0.655--0.662 clause): cut the uncomputed inference

Current:
> From $-0.6$ to $-0.3$ mid-depth gamma was 0.655--0.662 in all twelve runs, which we infer is the value the kernel
> gives when S carries the most power at every gamma frequency. It was not computed separately; over $-0.6$ to
> $-0.3$ the observed value is 0.80, \rec{D1}, \rec{C3}.

Proposed:
> From $-0.6$ to $-0.3$ mid-depth gamma was 0.655--0.662 in all twelve runs, against 0.80 observed, \rec{D1}, \rec{C3}.

## Site B — results.tex, new paragraph after the scorer paragraph ending "(Fig.~\ref{fig:scorer})." (d-016)

> Independent spiking at a run's block rates sets a floor for these outcomes. On seeds 1--3 the reference's $r_{ab}$,
> 0.83--0.86, lay 34.7--36.6 null SD above its floor, $-0.57$ to $-0.56$. Its $r_{gm}$, 0.14--0.41, and mid-depth
> gamma, 0.23--0.26, lay below their floors, 0.48--0.49 and 0.32--0.33, with $z$ from $-23.1$ to $-5.5$ and from
> $-5.0$ to $-3.4$. No draw of independent spiking crossed the two band profiles, against crossings on seeds 1 and 3.
> Each of these labels held after Holm correction, adjusted $p = 0.042$, 0.014 for the crossings. The three T8B
> reference runs gave the same labels, with crossings on all three. The floor's $r_{gm}$ is below the 0.6
> criterion, and its mid-depth gamma is about 0.33 against the observed 0.85. The reference's alpha-beta profile
> therefore exceeds what its block rates give through the readout, and its gamma map falls below that, \rec{D26}.
> [Optional, Hamm's decision 2; the manuscript's one hedge if kept:] We infer that the alpha-beta excess need not
> come from network rhythm, since the floor keeps neither per-cell rate differences nor rate changes in time.

Sources (t8_ref s1, s2, s3): r_ab z 34.67, 35.5, 36.6; null mean −0.561, −0.561, −0.566 (rounded outward to
−0.57/−0.56). r_gm 0.400, 0.137, 0.407; null 0.486, 0.479, 0.487; z −6.0, −23.1, −5.5. Mid gamma 0.258, 0.264, 0.231;
null 0.329, 0.323, 0.325; z −4.1, −3.4, −5.0. Crossing π 0.000 on all three; observed true on s1, s3. Holm-adjusted
p 0.0419 for every continuous label of these runs (raw 0.0020, mid gamma s2 raw 0.0040); crossing 0.0140 (m = 7).
T8B ref s1--3: same labels, crossing true and π 0.000 on all three.

## Site C — results.tex:113 and discussion.tex:32 (d-017)

Site B gives the reference's mid-depth gamma floor; Site C adds only the other 15 runs. Add after "...which the
data cannot split into a weak M and a strong S." (results.tex:113):
> Mid-depth gamma lay below the independent-spike floor in every other run tested as well, the T8B control arms and
> the weight runs, $z$ from $-22.8$ to $-2.1$ over all 21.

Delete the duplicate inference in the Discussion (discussion.tex:32), keeping the Results instance:
> We infer that its 50--150 Hz power comes from the tails of these rhythms and from S.

Source: mid_gamma z over 21 runs, min −22.8 (e2x wesM0p5), max −2.1 (e2x wpeM1p25); 21 of 21 labelled below.
Note for Hamm: the next Discussion sentence ("Because the map is relative, we infer that the deficit is M's gamma
being small compared with S's ...") repeats Results:113 as well; not in this draft's scope (manuscript rule:
no repetition).

## Site D — results.tex:261, after "No setting passed." (d-031)

> Against independent spiking at their block rates, the three runs tested all had $r_{ab}$ above the floor; $r_{gm}$
> lay above it only in the E$\to$E 1.68-fold run with E$\to$SST halved, 0.64 against 0.44, $z = 8.5$, and below it
> at PV$\to$E 1.25 and at PV$\to$E 1.5 with E$\to$PV 1.5.

Source: wesM0p5 r_gm 0.643, null 0.440, z +8.5, Holm 0.0419; wpeM1p25 r_gm z −3.3 (raw 0.0040, Holm 0.0419);
wpeM1p5_wepM1p5 r_gm z −9.4; r_ab z +12.3, +31.5, +28.1.

## Site E — methods.tex, new paragraph at the end of "Readouts" (Methods home for Sites B--D)

> Independent-spike floor. Twenty-one stored runs were rescored: the T8 and T8B reference and the four T8B control
> arms on seeds 1--3, and three weight runs. Each model was rebuilt from its record and its edge table checked
> against the record. A block's rate was its spike count after the 2 s discard divided by its cell count and 6 s.
> Each of 500 draws replaced every cell's spikes with an independent homogeneous Poisson train at its block's rate,
> and readout weights rebuilt from the record, with the stored filter and scorer, gave $r_{ab}$, $r_{gm}$, mid-depth
> gamma and the crossing call. The floor omits the external drive, per-cell rate differences and rate changes in
> time. For a continuous outcome, $z$ is the observed value minus the draw mean over the draw SD, and $p$ is
> two-sided, $(1 + \#\{|Y_\text{null} - \bar Y| \ge |Y_\text{obs} - \bar Y|\})/501$; for the crossing,
> $p = (1 + \#\text{crossing draws})/501$ in runs that cross. Holm's correction runs over the 21 runs for each
> continuous outcome and over the 7 crossing runs. A run is above or below the floor when its adjusted $p < 0.05$,
> by the sign of $z$; 0.002, the smallest attainable $p$, bounds resolution. Rules and checks were sealed before
> the run; one check was demoted to a diagnostic before execution, the only change to the reviewed code. Stored
> verdicts were reproduced to $4.3\times10^{-14}$. The rebuilt readout weights equal those verified against the
> full spikes for one run; for the other 20 they rest on matching edge tables and the same code. In that run, 20
> draws with M's E cells modulated at 80 Hz, depth 0.5, gave mean mid-depth gamma 0.350 against a detection
> threshold of 0.339. No planted deficit was tested, so the below labels have no positive control. The analysis is
> retrospective and changes no stored verdict, \rec{D26}.

## Site F — supplement.tex records table, new row after D25

> D26 & independent-spike floor (Test 1): per-run nulls, summary and receipt
> \path{docs/receipts/null\_poisson\_2026-12-04.md}; SHA-256 in \path{data/outside\_d6\_sha256.txt} &
> \path{results/lansa_nulls/poisson/summary.json} \\

(`outside_d6_sha256.txt` gains the two SHA-256 lines when applied.)

## Site G — abstract (d-002), one sentence, optional

After "...and 0.18--0.31 across 12 runs.":
> For the reference, independent spiking at the same block rates gives more mid-depth gamma, 0.32--0.33.

Abstract is 282 words now (`wc -w` on the abstract body with `\citep{...}` removed; d-002 asks ≤250 or Hamm keeps
the length); this adds 15. Other runs' floors span 0.25--0.67, so the sentence names the reference.

Review (independent, 2026-12-04): ACCEPT with corrections; all six applied (line cites; rebuilt weights; seal
limits in Methods; label rule; Site B criterion wording and inference marked; Site C/G scope).

## Decisions for Hamm

1. Accept, edit or reject Sites A--F (G separately).
2. Site B's last sentence is the receipt's INFERRED reading, stated as a limit of the null; keep or cut.
