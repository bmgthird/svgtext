import re
import xml.etree.ElementTree as ET
from pathlib import Path

import cnsplots as cns
import matplotlib.pyplot as plt
from matplotlib.text import Text

__all__ = ["savefig", "merge_svg_text", "plain_greek"]

GREEK = dict(zip(
    "alpha beta gamma delta epsilon theta kappa lambda mu nu pi rho sigma tau phi chi psi omega "
    "Gamma Delta Theta Lambda Pi Sigma Phi Psi Omega".split(),
    "αβγδεθκλμνπρστφχψωΓΔΘΛΠΣΦΨΩ",
))

def plain_greek(fig):
    # a lone "$\\lambda$" gets its own textbox in the SVG; a literal λ doesn't.
    # Greek inside longer mathtext (e.g. with a subscript) is left alone.
    for text in fig.findobj(Text):
        old = text.get_text()
        new = re.sub(r"\$\\([A-Za-z]+)\$", lambda m: GREEK.get(m.group(1), m.group(0)), old)
        if new != old:
            text.set_text(new)

def numerical_subscript(fig):
    # matplotlib's mathtext doesn't support numerical subscripts, so replace them with Unicode.
    for text in fig.findobj(Text):
        old = text.get_text()
        # this should work for any number of digits, e.g. $_1234567890$ -> ₁₂₃₄₅₆₇₈₉₀
        new = re.sub(r"\$_([0-9]+)\$", lambda m: "".join(chr(8320 + int(d)) for d in m.group(1)), old)
        if new != old:
            text.set_text(new)

def merge_svg_text(svg_path):
    # cnsplots exports via mutool, which positions every letter separately and splits
    # sub/superscripts + italics into separate <text>s. Keep only each run's starting x
    # and merge runs sharing a transform, so each label is one text object.
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    tree = ET.parse(svg_path)
    for parent in tree.iter():
        label = None
        for child in list(parent):
            # only touch mutool's text; matplotlib's own SVG fallback is left as is
            if not (child.tag.endswith("}text") and child.get("transform", "").startswith("matrix(")):
                label = None
                continue
            run = ET.Element(child.tag.replace("}text", "}tspan"), dict(child.attrib))
            run.text = child.text
            transform = run.attrib.pop("transform", None)
            run.attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
            for pos in ("x", "y"):
                if pos in run.attrib:
                    run.set(pos, run.get(pos).split()[0])
            if label is None or label.get("transform") != transform:
                label = ET.Element(child.tag, {"{http://www.w3.org/XML/1998/namespace}space": "preserve"})
                if transform:
                    label.set("transform", transform)
                label.tail = child.tail
                parent.insert(list(parent).index(child), label)
            label.append(run)
            parent.remove(child)
    tree.write(svg_path, encoding="utf-8", xml_declaration=True)

def savefig(filepath, *, fig=None, convert_subscripts=True, **kwargs):
    """
    cns.savefig(), with plain Greek and merged SVG textboxes.
    convert_subscripts=False disables numerical subscript conversion, 
    which is useful if, e.g., the font you're using doesn't have chars for
    the unicode subscript digits.
    """
    fig = fig or plt.gcf()
    plain_greek(fig)
    if convert_subscripts:
        numerical_subscript(fig)
    cns.savefig(filepath, fig=fig, **kwargs)
    path = Path(filepath).expanduser()
    if path.suffix.lower() == ".svg":
        merge_svg_text(path)
