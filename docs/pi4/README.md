# The `pi4` branch in pictures

Before on the left, after on the right. All of them are crops of the 3D layer
alone, dumped from the GPU raster at 3x on a Raspberry Pi 4
(`dsperate-headless --gpu3d --gpu3d-scale 3 --dump-3d-fine`), so the 2D of the
game is missing.

The pictures are small excerpts, kept only to show what a change does. The
games and their art belong to their owners; no ROM, save or texture file is
part of this repository.

## Textures at up to four times their size

`video.gpu3d_textures`: 1 (off) and 4. Why, how and what it costs is in the
commit "gpu3d: the game's textures redrawn at up to four times their size, kept
in memory".

New Super Mario Bros., the map: bushes, path and signs lose their steps.

![](textures-off-4x-nsmb.png)

Mario Kart DS, the demo race: the track is a little softer too.

![](textures-off-4x-mkds.png)

Style Savvy, the title.

![](textures-off-4x-style-savvy.png)

Castlevania: Dawn of Sorrow, a frame made of tiles of one texture. Here both
sides are at 4x: with the whole texture redrawn, dots of the tile beside it
showed at the seams; redrawn tile by tile they are gone. Commit "gpu3d: a tile
of a texture is redrawn by itself".

![](tiles-castlevania.png)

## Narrow polygons of a surface

A polygon narrower than a DS pixel is drawn as a line, which games made of
lines need. On a face made of such polygons it broke lashes and brows and left
holes. Commit "gpu3d: narrow polygons of a surface are no lines above 1x".

![](narrow-polygons-style-savvy.png)

The thinnest, an eighth of a pixel or less, came and went as dashes on the jaw
and the ear while the model moved. Commit "gpu3d: threads of a surface are no
lines either above 1x".

![](threads-style-savvy.png)
