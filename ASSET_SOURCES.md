# Asset and model sources

This file records the known source information for assets currently used by the AnatoLens prototype. Re-check each upstream page before public redistribution or a future release.

## Anatomy images

### `assets/heart.png`
- Source page: https://commons.wikimedia.org/wiki/File:Human_heart.png
- Author: Mikael Häggström
- Source page currently identifies the image as dedicated to the public domain by its author.
- Original dimensions: 160 × 300 px.

### `assets/liver.png`
- Source page: https://commons.wikimedia.org/wiki/File:Liver_(transparent).png
- Author: Mikael Häggström
- Source page currently identifies the image as dedicated to the public domain by its author.
- Original dimensions: 283 × 199 px.

### `assets/lungs_only.png`
- Generated specifically for this prototype with OpenAI image generation, based on a prompt for an educational illustration of lungs without a heart.
- This is a generated illustrative asset, not a clinically validated anatomical reference.
- Review the visual accuracy and applicable platform terms before external redistribution.

### Earlier lungs files
`lungs.png` and `lungs_transparent.png` were intermediate assets used during background-removal experiments. The current overlay configuration uses `lungs_only.png`. They do not need to be included in the initial public repository unless retained for development history.

## Pose model

- Model file: `pose_landmarker_lite.task`
- Download URL: https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task
- Official task documentation: https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker
- The model binary is not included in the repository. Download it separately and review the upstream model/package terms before redistribution.
