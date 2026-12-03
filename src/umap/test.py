import pandas as pd

# mean distance of each compound to the plate's DMSO centre
cellprofiler = {
    'dmso': 19.597, 'biotin': 21.851, 'nicotine': 22.245, 'cortisol': 22.526,
    'tobramycin': 23.471, 'quercetin': 23.610, 'ampicillin': 23.669, 'aspirin': 25.060,
    'ibuprofen': 26.129, 'melatonin': 26.934, 'retinoic_acid': 27.507, 'nocodazole': 27.540,
    'curcumin': 27.628, 'butylparaben': 28.505, 'resveratrol': 28.869, 'colchicine': 29.631,
    '7-ethylcamptothecin': 31.525, 'rapamycin': 34.057, 'rotenone': 35.064,
    'cycloheximide': 40.703, 'vorinostat': 47.082,
}
cloome = {
    'cortisol': 0.163, 'dmso': 0.202, 'ampicillin': 0.212, 'curcumin': 0.251,
    'aspirin': 0.253, 'tobramycin': 0.272, 'nicotine': 0.277, 'ibuprofen': 0.279,
    'biotin': 0.281, 'butylparaben': 0.282, 'melatonin': 0.288, 'quercetin': 0.297,
    'resveratrol': 0.306, 'retinoic_acid': 0.308, 'rapamycin': 0.375, 'rotenone': 0.381,
    'nocodazole': 0.397, 'vorinostat': 0.435, '7-ethylcamptothecin': 0.517,
    'colchicine': 0.577, 'cycloheximide': 0.658,
}

df = pd.DataFrame({'cellprofiler': cellprofiler, 'cloome': cloome})

spearman_corr = df['cellprofiler'].corr(df['cloome'], method='spearman')
print("Spearman Correlation:", spearman_corr)
