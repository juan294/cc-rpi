# Regression in the current change

A saved score of 39 read back as 43 after the scoring rule changed. The shared formatter still returned 39. The route recalculated the score on load.

The route test saves 39, changes the live rule to return 43 and opens the saved page. Restoring recalculation on the route fails the assertion with `expected 39, got 43`. Reading the stored value passes. A new calculation still returns 43.

This fictional example belongs with the fix and its test.
