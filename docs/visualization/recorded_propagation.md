# Recorded neural propagation explorer (experimental)

`jomission.visualization.propagation.build_propagation_figure` accepts a recorded
JaxFNE spike matrix `[time_step, neuron]`, the matching model edge-list
`pre/post/delay_steps`, and a declared neuron layout `[neuron, xyz]`.
`dt_ms` converts frame indices to milliseconds. The caller supplies the
trajectory ID and source SHA; no synthetic signal is generated in production.

Each moving dot depicts a presynaptic spike's **scheduled synaptic arrival**.
It is **not** an ion, physical charge packet, membrane potential, LFP,
or evidence of an oscillation. Delay 0 is rendered at the postsynaptic node.
For oscillations, compare the same recorded trajectories to the separately
validated spectral and raster observables; do not infer frequency or phase
from this animation.

The layout coordinates are schematic and have no physical units unless
the caller documents a calibrated embedding. This module does not change
V0-V3 or sealed results. It is opt-in and does not publish a scientific claim.

Acceptance remaining: run synthetic timing tests, real JaxFNE trajectory
smoke with exact model/engine SHA and units, independent reviewer, browser
render/performance check. Until then, runtime and visual acceptance UNKNOWN.
