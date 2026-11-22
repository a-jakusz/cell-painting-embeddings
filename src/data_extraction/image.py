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

