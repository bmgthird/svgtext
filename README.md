# svgtext

`cns.savefig()`, but it keeps text together where it can (instead of those annoying per-letter textboxes).

In the terminal:
`uv add --editable PATH/TO/svgtext`

Then, in the script:
```python
from svgtext import savefig
# ...
# cns.figure() etc.
# ...
savefig("fig.svg")                             # current figure
savefig("fig.svg", convert_subscripts=False)   # keyword arg, default true, convert $_123$ to ₁₂₃
savefig("fig.svg", fig=fig)                    # extra args are passed to cns.savefig()
```

Lone mathtext Greek (`$\lambda$`) becomes a literal character, which also changes the
figure object itself. Unfortunately, italics and alphabetical sub/superscripts still 
split textboxes.  Numerical subscripts should work tho.
This text merging only applies when mutool is installed/used for svg export.
