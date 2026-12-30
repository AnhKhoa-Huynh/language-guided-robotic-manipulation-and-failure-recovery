# Walk through one failure

Start with seed 100 in results/100.json. Find the shift condition and compare the first two entries of actions for adaptive execution. Each entry records simulation time, color, measured source in meters and target pad. Match each source with observations. The first measurement preceded the disturbance. On the second attempt the color stayed the same and the source changed.

## Three calculations to reproduce

1. The camera spans 720 mm. Divide by 240 pixels to get 3 mm per pixel. Pixel (129.5, 109.5) lies 10 pixels right and 10 above the optical center. Its world position is (480, 30) mm. Averaging mask pixels can give subpixel estimates.
2. The hand Jacobian maps seven joint velocities to three linear and three angular velocities. For a six-component pose error e, the solver applied Δq = Jᵀ(JJᵀ + 0.001I)⁻¹e, clipping each increment to 0.15 radians. Damping limits amplification near singularities. A converged hand pose still needs valid joint angles. The servo reference used 3t² - 2t³ for t between zero and one, giving zero endpoint slopes.
3. For each seed subtract the fixed success fraction from the adaptive fraction across the four actionable conditions. Average those 12 differences. The resulting 0.4375 gain depends on the benchmark mix. A cell with 12 successes in 12 trials still has a Wilson lower bound around 0.76.

## Questions for discussion

**What did feedback change?** The fixed policy continued to the blue cube after missing red. Verification saved movement by stopping. Replanning used the new red position to generate another transfer. All three tracked joint references through feedback.

**Did the robot diagnose a broken gripper?** No. The experimenter knew which fault was injected. The robot observed only that the destination test failed. Repeating a command would be inappropriate for a persistent hardware fault.

**Why do the language and robot scores differ?** The robot comparison held interpretation fixed using short controlled expressions. The separate local classifier had to infer a goal code. Its rejection rate and its mistakes require separate measurement.

**Can this run on a Panda in a lab?** No hardware interface is provided. Real deployment would need calibrated sensing, collision checking, force and speed limits, an independent stop mechanism and supervised validation.

**How should I explain it?** Describe the two-cube task, show the matched failure video and state the denominator. Explain why three IK failures matter. Distinguish the simulation, the role of assistance in implementation and what you independently reproduced.

## Exercises

- Predict the second action of each policy after the jam. Check seed 101. A fixed plan proceeds to blue, verification stops, and recovery retries red.
- Inspect ablation.py, which retries a stale source coordinate. Before running it, write down which fault should benefit and why. Use a fresh results directory.
- Change one camera threshold. Report both missing detections and localization error conditional on detection. Dropping difficult examples can make mean error look better.
- Try a negated sentence outside the grammar. Describe the risk of keyword matching and design a conservative rejection test before adding new vocabulary.
