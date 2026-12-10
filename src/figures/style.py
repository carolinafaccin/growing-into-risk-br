"""Figure style: the brand (brand.py, synced from the lina-brand repository) plus this
repository's source line. Colors, palettes and helpers come from brand.py; edit them there."""
from src.figures import brand
from src.figures.brand import *  # noqa: F401,F403  colors, data palettes, header, scalebar, halo, save...

SOURCE = "Source: SGB susceptibility maps (harmonized); IBGE censuses 2010 and 2022 and CNEFE addresses. Own calculations."
REPO = "github.com/carolinafaccin/growing-into-risk-br"


def setup():
    """Set the fonts (Source Code Pro, if installed) and the matplotlib defaults."""
    brand.setup()


def footer(fig, note=SOURCE):
    brand.footer(fig, note, REPO)
