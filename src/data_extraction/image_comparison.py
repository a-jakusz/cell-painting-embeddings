from matplotlib import pyplot as plt
import tifffile

# script to show check chosen images
img = tifffile.imread(files='data/images/source_7/20210723_Run2/dmso/CP2-SC1-01_G02_s1.tif')   # (5, 1080, 1080)

fig, ax = plt.subplots(2, 5)
ax[0,0].imshow(img[0], cmap='gray')   # 0 = DNA, 1 = ER, 2 = Mito, 3 = AGP, 4 = RNA
ax[0,1].imshow(img[1], cmap='gray')
ax[0,2].imshow(img[2], cmap='gray')
ax[0,3].imshow(img[3], cmap='gray')
ax[0,4].imshow(img[4], cmap='gray')

img = tifffile.imread(files='third_party/cloome/example/images/Hoechst.tif')
ax[1,0].imshow(img, cmap='gray')
img = tifffile.imread(files='third_party/cloome/example/images/ERSyto.tif')
ax[1,1].imshow(img, cmap='gray')
img = tifffile.imread(files='third_party/cloome/example/images/Mito.tif')
ax[1,2].imshow(img, cmap='gray')
img = tifffile.imread(files='third_party/cloome/example/images/Ph_golgi.tif')
ax[1,3].imshow(img, cmap='gray')
img = tifffile.imread(files='third_party/cloome/example/images/ERSytoBleed.tif')
ax[1,4].imshow(img, cmap='gray')
plt.show()


# Compare channels of a JUMP tif (top row, layer name above) with the corresponding
# CLOOME example images (bottom row, layer name below).
JUMP_PATH = 'data/images/source_7/20210803_Run5/nicotine/CP5-SC1-25_P02_s1.tif'   # (5, 1080, 1080)
CLOOME_DIR = 'third_party/cloome/example/images'

# (JUMP channel index, JUMP layer name, CLOOME file, CLOOME layer name)
CHANNELS = [
    (0, 'DNA', 'Hoechst.tif', 'Hoechst'),
    (1, 'ER', 'ERSyto.tif', 'ERSyto'),
    (2, 'Mito', 'Mito.tif', 'Mito'),
    (3, 'AGP', 'Ph_golgi.tif', 'Ph_golgi'),
    (4, 'RNA', 'ERSytoBleed.tif', 'ERSytoBleed'),
]


def compare_channels(jump_path=JUMP_PATH, cloome_dir=CLOOME_DIR):
    jump_img = tifffile.imread(jump_path)
    fig, ax = plt.subplots(2, len(CHANNELS), figsize=(3 * len(CHANNELS), 6.5))
    for col, (idx, jump_name, cloome_file, cloome_name) in enumerate(CHANNELS):
        ax[0, col].imshow(jump_img[idx], cmap='gray')
        ax[0, col].set_title(jump_name)
        ax[1, col].imshow(tifffile.imread(f'{cloome_dir}/{cloome_file}'), cmap='gray')
        ax[1, col].set_xlabel(cloome_name)
    for a in ax.ravel():
        a.set_xticks([])
        a.set_yticks([])
    fig.tight_layout()
    plt.show()


compare_channels()



# Colored multi-channel view of already extracted JUMP images (adapted from display_site).
import glob
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

IMAGES_ROOT = 'data/images/source_7'
JUMP_CHANNEL_RGB = {   # order matches the channel axis of the tif
    'DNA': '#0000FF',    # Blue
    'ER': '#00FF00',     # Green
    'Mito': '#FF0000',   # Red
    'AGP': '#FF7F00',    # Orange
    'RNA': '#FFFF00',    # Yellow
}


def display_site(path, label, int_percentile=99.5):
    """Plot all channels of one extracted JUMP tif in colors, label in the last subplot."""
    img = tifffile.imread(path)   # (5, H, W)
    n_rows, n_cols = 2, 3
    axes = plt.subplots(n_rows, n_cols, figsize=(2.6 * n_cols, 2.6 * n_rows))[1].ravel()

    for ax, (i, (channel, rgb)) in zip(axes, enumerate(JUMP_CHANNEL_RGB.items())):
        cmap = LinearSegmentedColormap.from_list(channel, ('#000', rgb))
        ax.imshow(img[i], vmin=0, vmax=np.percentile(img[i], int_percentile), cmap=cmap)
        ax.axis('off')
        ax.text(0.05, 0.95, channel, ha='left', va='top', fontsize=18, color='black',
                bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.3'),
                transform=ax.transAxes)

    axes[-1].text(0.5, 0.5, label, ha='center', va='center', fontsize=20, color='black',
                  transform=axes[-1].transAxes)
    axes[-1].axis('off')
    plt.tight_layout()


for compound in ['aspirin', 'ibuprofen', 'nicotine', 'vorinostat', 'cortisol', '7-ethylcamptothecin', 'cycloheximide', 'retinoic_acid', 'colchicine', 'rapamycin']:
    files = sorted(glob.glob(f'{IMAGES_ROOT}/*/{compound}/*.tif'))
    display_site(files[0], label=compound)
plt.show()
