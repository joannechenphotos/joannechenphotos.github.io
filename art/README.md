# How the pond artwork was made

Source: Claude Monet, *Water Lilies*, 1906. Art Institute of Chicago, 1933.1157. Public domain.
Scan: <https://commons.wikimedia.org/wiki/File:Claude_Monet_-_Water_Lilies_-_1933.1157_-_Art_Institute_of_Chicago.jpg> (3000 × 2887)

1. `1-retouch.py` paints out the original blossoms using matching brushwork from nearby.
2. `2-cut-out.py` cuts out four blossoms and six lily pads.
3. `3-compose.py` pairs blossoms with pads, makes the white and yellow versions, and draws the water mask.
4. `4-export.py` writes the finished images to `src/assets/pond/`.
5. `5-ribbon.py` paints the two ribbons. They are original artwork, drawn in code; the name on them is live text.
6. `6-paper.py` paints the dark green watercolor paper behind the welcome text.
7. `9-split.py` splits each botanical plate into its separate plants, in `art/scan/botanical/plants/`. None of these is used on the site at present; they are kept for review.
8. `10-vine.py` grows the vine border around the portrait from two stem drawings.

The plants and stems come from Art Nouveau plates; every source is listed in `botanical-credits.md`.

You only need these to change the artwork. To run them: save the scan as `art/scan/monet.jpg`, create `art/out/`,
run `pip install numpy opencv-python-headless`, then run the scripts in order from inside `art/`.
