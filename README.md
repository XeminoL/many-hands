<img align="right" width="330" src="pictures/receipt.gif" alt="A paper receipt printing out who worked on a 40 dollar piece of clothing">

# Many Hands

Somebody sewed your shirt. Somebody else wove the cloth, grew the cotton and drove the truck. Type in what you paid and this prints a receipt with their hours on it, the country they worked in and what came back to them in wages.

[Ring something up](https://xeminol.github.io/many-hands/)

You can tap a line at the bottom of the receipt to see who those people had to buy from, and keep going back as far as you like.

<br clear="right">

![A shirt with paper tags on strings, one tag for each kind of work inside it](pictures/shirt.svg)

It also runs from a copy of this folder with `python open_shop.py`.

The trade figures come from [EXIOBASE](https://doi.org/10.5281/zenodo.5589597) by Stadler and others (CC BY-SA 4.0), and the rest from the OECD, Eurostat and the World Bank. `python -m books.shelf` fetches them again and `python -m books.print_books` turns them into the files the page reads. Both need numpy.