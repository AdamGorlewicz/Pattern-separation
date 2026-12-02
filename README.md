# Temporal pattern separation in MEA recordings

`pattern_separation.py` analyzes temporal pattern separation in multielectrode array (MEA) recordings using the Pearson-correlation approach described by Madar, Ewell, and Jones (2019). It takes stimulation and response timestamps exported from MATLAB.

## Analysis

The script aligns event times to the start of each stimulation train and bins them into count vectors. For two vectors $u$ and $v$, it computes Pearson's correlation:

$$
\rho(u,v)=
\frac{\sum_b (u_b-\bar u)(v_b-\bar v)}
{\sqrt{\sum_b (u_b-\bar u)^2}\sqrt{\sum_b (v_b-\bar v)^2}}.
$$

For two different stimulation trains $i$ and $j$, let $x_i$ and $x_j$ be their count vectors from the first repetition. Let $y_{i,r}$ be the response to train $i$ on repetition $r$. The input and output correlations are

$$
R_{\mathrm{input}}(i,j)=\rho(x_i,x_j),
\qquad
R_{\mathrm{output}}(i,j)=
\frac{1}{|V_{ij}|}\sum_{(r,s)\in V_{ij}}\rho(y_{i,r},y_{j,s}),
\qquad i<j.
$$

Here $V_{ij}$ contains the repetition pairs $(r,s)$ with a defined correlation. If $V_{ij}$ is empty, the output mean is undefined. Comparing the two values gives the pairwise decorrelation:

$$
D(i,j)=R_{\mathrm{input}}(i,j)-R_{\mathrm{output}}(i,j).
$$

A positive $D$ means the responses are less correlated than the corresponding inputs. For each response stream and input set, the script also reports an overall output correlation by averaging all defined response correlations for which $i<j$. These calculations follow Madar et al.'s approach of comparing responses to distinct stimulation trains.

## Usage and outputs

Edit the settings in `pattern_separation.py` to specify the MATLAB v7.3 file, the variables containing stimulation and response timestamps, and the output folder. Set the number of trains, number of repetitions, train duration, and bin width to match your data and analysis.

```bash
python -m pip install mat73 numpy pandas matplotlib plotly seaborn xlsxwriter
python pattern_separation.py
```

The script generates rasters, correlation heatmaps, and Excel workbooks. The `corrcoef` sheet contains the full correlation matrix. The `pairwise` sheet reports input similarity, output similarity, their difference, and the number of valid response comparisons for each pair of input trains. A separate workbook summarizes the mean correlations by input set and response stream.

## References

- Madar, A. D., Ewell, L. A., & Jones, M. V. (2019). Pattern separation of spiketrains in hippocampal neurons. *Scientific Reports*, 9, 5282. [doi:10.1038/s41598-019-41503-8](https://doi.org/10.1038/s41598-019-41503-8)
- Madar, A. D., Ewell, L. A., & Jones, M. V. (2019). Temporal pattern separation in hippocampal neurons through multiplexed neural codes. *PLOS Computational Biology*, 15(4), e1006932. [doi:10.1371/journal.pcbi.1006932](https://doi.org/10.1371/journal.pcbi.1006932)
