# How the pond artwork was made

Source: Claude Monet, *Water Lilies*, 1906. Art Institute of Chicago, 1933.1157. Public domain.
Scan: <https://commons.wikimedia.org/wiki/File:Claude_Monet_-_Water_Lilies_-_1933.1157_-_Art_Institute_of_Chicago.jpg> (3000 × 2887)

1. `1-retouch.py` paints out the original blossoms using matching brushwork from nearby.
2. `2-cut-out.py` cuts out four blossoms and six lily pads.
3. `3-compose.py` pairs blossoms with pads, makes the white and yellow versions, and draws the water mask.
4. `4-export.py` writes the finished images to `src/assets/pond/`.
5. `5-ribbon.py` paints the two ribbons. They are original artwork, drawn in code; the name on them is live text.
6. `6-paper.py` paints the watercolor paper and the brushstroke button.
7. `7-frame.py` cuts the gilt frame out of its background.

The frame is from the Minneapolis Institute of Art, 98.213, 19th century, and held Manet's *The Smoker*. Public domain.
Photo: <https://commons.wikimedia.org/wiki/File:Frame_-_98.213_-_Minneapolis_Institute_of_Arts.jpg>

You only need these to change the artwork. To run them: save the scan as `art/scan/monet.jpg` and the frame photo as `art/scan/frame.jpg`, create `art/out/`,
run `pip install numpy opencv-python-headless`, then run the scripts in order from inside `art/`.
