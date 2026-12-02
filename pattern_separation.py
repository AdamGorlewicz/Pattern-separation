# -------------path to the matlab file with data-------------

data_file = r"H:\Wyniki\Ephys pattern separation\kraków\180626\gabazyna\2026-04-10T18-18-52vDG_PS_stym105_15uA_MEA4_2_ch41.mat"

# -------------path to output folder where the results of the analysis will be stored-------------

output_folder = r"H:\Wyniki\Ephys pattern separation\kraków\180626\gabazyna\result"

# -------------stimulation-------------

stim_single_pulse_start = "V2026_04_10T18_18_52vDG_PS_stym105_15uA_MEA4_2_Ch391"   # channel containing each stimulation pulse start
stim_single_train_start = "V2026_04_10T18_18_52vDG_PS_stym105_15uA_MEA4_2_Ch393"  # channel containing each stimulation train start

# -------------cells-------------

cells = ["V2026_04_10T18_18_52vDG_PS_stym105_15uA_MEA4_2_Ch108"] # strings defining the names of channels with responses
cells_names = ['cell1'] # strings defining the names of cells

# -------------inputsets-------------

inputsets_names = ['inputset 1', 'inputset 2'] # strings defining the names of inputsets


# -------------DO NOT CHANGE BELOW THIS LINE-------------

# -------------general settings-------------

trains = 5 # the number of trains in inputset
train_length = 2 # length of the single train is seconds
repetitions = 5 # the number of repetitions for each inputset
shade = '#993404' # color used for raster plots
bin_width = 0.001  # binning time in s

# -------------modules-------------

import mat73 as matload # this module loads matlab data (https://pypi.org/project/mat73/)
import numpy as np # library for scientific computing and data science in Python (https://numpy.org/)
import pandas as pd # library for data analysis in Python (https://pandas.pydata.org/)
import matplotlib.pyplot as plt # library for creating static, animated, and interactive visualizations in Python (https://matplotlib.org/)
import plotly.graph_objects as go # plotly library for interactive graphs (https://plotly.com/)
import seaborn as sns # library for statistical data visualization (https://seaborn.pydata.org/)
import warnings
import xlsxwriter # this modile creates excell files with python (https://xlsxwriter.readthedocs.io/)
from matplotlib import colors

# -------------definitions-------------

# this function creates colormap
def blues_to_browns(n=256):
# this function creates brown colormap
    color_list = [(0.0, "#ffffff"),(0.1, "#f3e2c0"),(0.4, "#c08b52"),(1.0, "#4b2e05")]    
    brown_gradient = colors.LinearSegmentedColormap.from_list("BrownBlues_fast", color_list,N=n)
    return brown_gradient
shademap = blues_to_browns() #colormap used for correlation matrices

def plot_data(no_cells, mat_data, stim_times, response_times, output_folder, file_name):
# this function plots stimulation protocol as well as reply of cells and saves the plot into tiff file
    for i in range(no_cells):
        response_times[i] = np.array(mat_data[cells[i]]['times'])
    data_for_plotting = [None] * (no_cells+1)
    for i in range(no_cells):
        data_for_plotting[i] = response_times[i]
    data_for_plotting[no_cells] = stim_times
    maximum = [
        max(events)
        for events in data_for_plotting
        if len(events) > 0]
    recording_time = round(max(maximum, default=0) + 100)
    fig, axes = plt.subplots(figsize=(14, 3))
    axes.tick_params(width=2)
    for axis in ['top','bottom','left','right']:
        axes.spines[axis].set_linewidth(2)
    axes.eventplot(data_for_plotting, orientation="horizontal", lineoffsets=[1], linewidth=1, linelengths=0.8, color=shade)
    axes.grid(False)
    axes.spines['top'].set_visible(False)
    axes.spines['left'].set_visible(False)
    axes.spines['right'].set_visible(False)
    axes.set(xlim=(0, recording_time), ylim=(-1, no_cells+1), yticks=[])
    plt.xticks(fontsize=24)
    axes.set_title('data rasters', fontsize=24)
    axes.set_xlabel(u" time [s]", fontsize=24)
    axes.tick_params(axis='y', colors='black', labelcolor ='black', width=0)
    axes.set_yticks(list(range(0, no_cells+1)))
    ylabels = cells_names + ['stimulation']
    axes.set_yticklabels(ylabels, fontsize=24)
    fig.savefig(output_folder + '\\' + file_name + '.tif', dpi=300, bbox_inches="tight")
    plt.close()
    
    
def plot_data_interactive(no_cells, mat_data, stim_times, response_times, output_folder, file_name):
# this function plots stimulation protocol as well as reply of cells and saves the plot into html file
    fig = go.Figure()
    line_height = 0.35
    for i in range(no_cells):
        response_times = np.array(mat_data[cells[i]]['times'])
        x = []
        y = []
        for t in response_times:
            x.extend([t, t, None])
            cell_y = i + 1
            y.extend([cell_y-line_height, cell_y+line_height, None])
        fig.add_trace(go.Scatter(x=x, y=y, mode='lines', name=cells_names[i], line=dict(width=1, color =shade)))
    stim_y = 0
    x = []
    y = []    
    for t in stim_times:
        x.extend([t, t, None])
        y.extend([stim_y-line_height, stim_y+line_height, None])
    fig.add_trace(go.Scatter(x=x, y=y, mode='lines',name='stimulation',line=dict(width=1, color =shade)))
    fig.update_layout(width=1200, height=250, title=dict(text='data rasters',x=0.5,font=dict(size=24)),
        xaxis=dict(title='time [s]',title_font=dict(size=20),tickfont=dict(size=18),showgrid=False),
        yaxis=dict(tickmode='array',tickvals=list(range(no_cells + 1)), ticktext=['stimulation'] + cells_names,tickfont=dict(size=18),showgrid=False),
        plot_bgcolor='white',
        paper_bgcolor='white',
        showlegend=True,
        margin=dict(l=120,r=30, t=60, b=60))
    fig.update_yaxes(autorange="reversed")
    fig.write_html(output_folder + '\\' + file_name + '.html')
    
def plot_inputsets_raster(inputsets,output_folder,file_name, bin_width):    
# this function plots inputset and saves plot into tiff file   
    for no_repetition in range(repetitions):
        n_bins = int(round(train_length / bin_width))
        time_bins = np.linspace(0.0, train_length, n_bins + 1)
        histogram = []
        for i in range(trains):
            hist, bins = np.histogram(inputsets[no_repetition][i], bins=time_bins)
            histogram.append(hist)
        R = np.corrcoef(histogram)
        values = R[np.tril_indices_from(R, k=-1)]
        Rmean = str(round(np.nanmean(values), 2)) 
        colorCodes = np.array([shade] * trains) 
        fig, axes = plt.subplots()   
        axes.tick_params(width=2)
        for axis in ['top','bottom','left','right']:
            axes.spines[axis].set_linewidth(2)    
        axes.grid(False)
        axes.spines['top'].set_visible(False)
        axes.spines['right'].set_visible(False)
        axes.spines['left'].set_visible(False)
        time_ticks = np.linspace(0, train_length, 5)
        axes.set(
            xlim=(0, train_length),
            ylim=(0, trains + 1),
            xticks=time_ticks,
            yticks=list(range(trains + 2)))
        axes.set_xticklabels(np.round(time_ticks, 3), fontsize=24)
        axes.set_yticklabels([''] + list(range(1, trains + 1)) + [''], fontsize=24)
        axes.tick_params(axis='y', colors='black', labelcolor ='black', width=0)
        axes.set_title('', y=1.10, fontsize=10)
        axes.set_ylabel(u"# input train", fontsize=24)
        axes.set_xlabel(u"time [s]", fontsize=24)
        axes.set_title(file_name + '\nR = ' + Rmean, fontsize=24)  
        axes.eventplot(inputsets[no_repetition], orientation="horizontal", lineoffsets=list(range(1, trains + 1)), linewidth=1, linelengths = 0.8, color=colorCodes)  
        fig.savefig(output_folder + '\\' + file_name + ' repetition ' + str(no_repetition+1) + ' raster.tif', dpi=300, bbox_inches="tight")
        plt.close()
        
        
def plot_inputset_matrix(inputsets,output_folder,file_name, bin_width):  
    # this function bins inputset into 1 ms bins, creates correlation matrix and saves it into tiff file  
    for no_repetition in range(repetitions):
        n_bins = int(round(train_length / bin_width))
        time_bins = np.linspace(0.0, train_length, n_bins + 1)
        histogram = []
        fig, axes = plt.subplots()
        fig.subplots_adjust(wspace = 0.5)
        colormap = shademap
        for i in range(trains):
            hist, bins = np.histogram(inputsets[no_repetition][i], bins=time_bins)
            histogram.append(hist)
        R = np.corrcoef(histogram)
        values = R[np.tril_indices_from(R, k=-1)]
        Rmean = str(round(np.nanmean(values), 2))
        sns.heatmap(R, cmap=colormap, vmax=1, vmin=0, center=0.5, square=True, linewidths=0.5, ax=axes, cbar_kws={"shrink": .5})
        axes.set_title(file_name + '\nR = ' + Rmean, y=1.10, fontsize=24)
        axes.set_ylabel(u"# input train", fontsize=24)
        axes.set_xlabel(u"# input train", fontsize=24)
        axes.set_xticklabels(list(range(1, trains + 1)),fontsize=24)
        axes.set_yticklabels(list(range(1, trains + 1)),fontsize=24)
        axes.tick_params(axis='x', width=0, colors='black', labelcolor ='black')
        axes.tick_params(axis='y', width=0, colors='black', labelcolor ='black', rotation = 0)
        axes.spines['right'].set_visible(False)
        axes.spines['top'].set_visible(False)       
        cbar = axes.collections[0].colorbar
        cbar.ax.tick_params(labelsize=16)
        cbar.set_label('corr. (R)', fontsize=16)  
        axes.tick_params(width=2)
        fig.savefig(output_folder + '\\' + file_name + ' repetition ' + str(no_repetition+1) + ' matrix.tif', dpi=300, bbox_inches="tight")
        plt.close()
        
# This function calculates correlations between responses to different input trains.
        
def mean_between_patterns(R_output, trains):
    rows, cols = np.tril_indices_from(R_output, k=-1)
    different_patterns = (rows % trains) != (cols % trains)
    values = R_output[rows[different_patterns], cols[different_patterns]]
    defined = values[~np.isnan(values)]
    return defined.mean() if defined.size else np.nan

# This function matches input correlation to the mean of its cross-pattern responses.

def pairwise_pattern_results(R, trains):
    R_output = R[trains:, trains:]
    response_indices = np.arange(len(R_output)).reshape(-1, trains)
    results = []
    for first, second in zip(*np.triu_indices(trains, k=1)):
        indices = np.ix_(response_indices[:, first], response_indices[:, second])
        values = R_output[indices]
        defined = values[~np.isnan(values)]
        r_input = R[first, second]
        r_output = defined.mean() if defined.size else np.nan
        results.append({
            'input_train_1': first + 1,
            'input_train_2': second + 1,
            'R_input': r_input,
            'R_output': r_output,
            'R_input - R_output': r_input - r_output,
            'valid_response_pairs': defined.size,
        })
    return pd.DataFrame(results)


def plot_datasets_raster(datasets,output_folder,file_name, bin_width):
   # this function plots datasetsset and saves the plot into tiff file 
    n_bins = int(round(train_length / bin_width))
    time_bins = np.linspace(0.0, train_length, n_bins + 1)
    histogram = []
    for i in range(trains, trains * repetitions + trains):
        hist, bins = np.histogram(datasets[i], bins=time_bins)
        histogram.append(hist)
    R = np.corrcoef(histogram)
    Rmean = str(round(mean_between_patterns(R, trains), 2))  
    colorCodes = np.array([shade] * len(datasets))  
    fig, axes = plt.subplots()   
    axes.tick_params(width=2)
    for axis in ['top','bottom','left','right']:
        axes.spines[axis].set_linewidth(2)
    axes.grid(False)
    axes.spines['top'].set_visible(False)
    axes.spines['right'].set_visible(False)
    axes.spines['left'].set_visible(False)
    
    dataset_length = trains + repetitions * trains  
    yticks = [i * trains for i in range(repetitions + 2)]    
    yticklabels = ['input']    
    for i in range(1, repetitions + 1):
        yticklabels.append(str(i))   
    yticklabels.append('')   
    axes.set(
        xlim=(0, train_length),
        ylim=(-1, dataset_length),
        xticks=np.linspace(0, train_length, 5),
        yticks=yticks)  
    axes.set_xticklabels(
        np.round(np.linspace(0, train_length, 5), 2),
        fontsize=24)
    axes.set_yticklabels(
        yticklabels,
        fontsize=24)
    axes.tick_params(axis='y', colors='black', labelcolor ='black', width=0)
    axes.set_title(file_name + '\nR = ' + Rmean, y=1.10, fontsize=24)
    axes.set_ylabel(u"output subsets    ", fontsize=24)
    axes.set_xlabel(u"time [s]", fontsize=24)
    axes.eventplot(datasets, orientation="horizontal", linewidth=2, linelengths = 0.8, color=colorCodes)
    axes.invert_yaxis()
    fig.savefig(output_folder + '\\' + file_name + ' raster.tif', dpi=300, bbox_inches="tight")
    plt.close()
    
def plot_datasets_matrix(datasets,output_folder,file_name, bin_width):  
    # this function bins dataset into 1 ms bins, creates correlation matrix and saves it into tiff file
    n_bins = int(round(train_length / bin_width))
    time_bins = np.linspace(0.0, train_length, n_bins + 1)
    histogram = []
    for i in range(trains * (repetitions + 1)):
        hist, _ = np.histogram(datasets[i], bins=time_bins)
        histogram.append(hist)
    R = np.corrcoef(histogram)
    n_input = trains
    R_output = R[n_input:, n_input:]
    Rmean = round(mean_between_patterns(R_output, trains), 2)
    fig, axes = plt.subplots()
    fig.subplots_adjust(wspace = 0.5)
    colormap = shademap
    sns.heatmap(R, cmap=colormap, vmax=1, vmin=0, center=0.5, square=True, linewidths=0, ax=axes, cbar_kws={"shrink": .5})
    axes.tick_params(axis='x', width=0, colors='black', labelcolor ='black', rotation = 0)
    axes.tick_params(axis='y', width=0, colors='black', labelcolor ='black', rotation = 0)   
    ticks = [trains / 2] + [trains + trains / 2 + trains * i for i in range(repetitions)]
    labels = ['input'] + [str(i+1) for i in range(repetitions)]   
    axes.set(xticks=ticks, yticks=ticks)  
    axes.set_xticklabels(labels, fontsize=24, rotation=90)   
    axes.set_yticklabels(labels, fontsize=24, rotation=0) 
    axes.set_xticklabels(labels, fontsize=24)
    axes.set_yticklabels(labels, fontsize=24)
    axes.tick_params(width=0)
    axes.tick_params(axis='x', colors='black', labelcolor ='black')
    axes.spines['right'].set_visible(False)
    axes.spines['top'].set_visible(False)
    axes.set_title(file_name + '\nR = ' + str(Rmean), y=1.10, fontsize=24)
    axes.set_ylabel(u"output subsets   ", fontsize=24)
    axes.set_xlabel(u"output subsets", fontsize=24)
    xtick_labels = axes.get_xticklabels()
    xtick_labels[0].set_rotation(90)
    axes.set_xticklabels(xtick_labels)
    cbar = axes.collections[0].colorbar
    cbar.ax.tick_params(labelsize=16)
    cbar.set_label('corr. (R)', fontsize=16)  
    fig.savefig(output_folder + '\\' + file_name + ' matrix.tif', dpi=300, bbox_inches="tight")
    plt.close()
    with pd.ExcelWriter(output_folder + '\\' + file_name + ' corrcoef.xlsx', engine='xlsxwriter') as writer:
        pd.DataFrame(R).to_excel(writer, sheet_name='corrcoef')
        pairwise_pattern_results(R, trains).to_excel(
            writer, sheet_name='pairwise', index=False
        )
    return Rmean
    
def save_results(mean_corrcoef):
    file_name = output_folder + '\\input output correlation.xlsx'
    workbook = xlsxwriter.Workbook(file_name)
    worksheet = workbook.add_worksheet('correlation')
    worksheet.write(0, 0, "")
    for col, name in enumerate(mean_corrcoef.columns, start=1):
        worksheet.write(0, col, name)
    for row, idx in enumerate(mean_corrcoef.index, start=1):
        worksheet.write(row, 0, idx)
        for col, value in enumerate(mean_corrcoef.loc[idx], start=1):
            if pd.isna(value):
                worksheet.write(row, col, 'NaN')
            else:
                worksheet.write(row, col, value)
    for col_num in range(len(mean_corrcoef.columns) + 1):
        if col_num == 0:
            values = [str(x) for x in mean_corrcoef.index]
            header = ""
        else:
            values = [str(x) for x in mean_corrcoef.iloc[:, col_num - 1]]
            header = str(mean_corrcoef.columns[col_num - 1])

        width = max(len(header), max(map(len, values))) + 2
        worksheet.set_column(col_num, col_num, width)
    workbook.close()
 
# -------------process-------------
warnings.filterwarnings("ignore", category=RuntimeWarning)
mat_data = matload.loadmat(data_file)
stim_protocol = np.array(mat_data[stim_single_pulse_start]['times'])
responses = list(range(len(cells_names)))
plot_data(len(cells_names), mat_data, stim_protocol, responses, output_folder, 'protocol raster')
plot_data_interactive(len(cells_names),mat_data,stim_protocol,responses,output_folder,'protocol raster')

#creating input sets
inputsets = [[[[] for _ in range(trains)] for i in range(repetitions)] for i in range(len(inputsets_names))]
for no_inputset in range(len(inputsets_names)):           
    for no_repetition in range(repetitions):
        for no_train in range(trains):
            idx = no_inputset * repetitions * trains + no_repetition * trains + no_train
            train_start = mat_data[stim_single_train_start]['times'][idx]
            inputsets[no_inputset][no_repetition][no_train] = [item0 for item0 in mat_data[stim_single_pulse_start]['times'] if train_start <= item0 < train_start + train_length]

for no_inputset in range(len(inputsets_names)):
    for no_repetition in range(repetitions):
        for no_train in range(trains):
            idx = no_inputset * repetitions * trains + no_repetition * trains + no_train
            offset = mat_data[stim_single_train_start]['times'][idx]
            inputsets[no_inputset][no_repetition][no_train] = [
    round(x - offset, 6)
    for x in inputsets[no_inputset][no_repetition][no_train]]

# plotting inputsets (rasterplot)
for no_inputset in range(len(inputsets_names)):    
    plot_inputsets_raster(inputsets[no_inputset],output_folder, inputsets_names[no_inputset], bin_width)     
    plot_inputset_matrix(inputsets[no_inputset],output_folder, inputsets_names[no_inputset], bin_width)
    
# calculating inputset internal correlation
inputset_corr = []
n_bins = int(round(train_length / bin_width))
time_bins = np.linspace(0.0, train_length, n_bins + 1)
for no_inputset in range(len(inputsets_names)):
    histogram = []
    for no_train in range(trains):
        hist, bins = np.histogram(
            inputsets[no_inputset][0][no_train],
            bins=time_bins)
        histogram.append(hist)
    R = np.corrcoef(histogram)
    values = R[np.tril_indices_from(R, k=-1)]
    inputset_corr.append(round(np.nanmean(values), 2))

# building datasets
datasets = [[[[] for i in range(trains + repetitions * trains)] for j in range(len(inputsets_names))] for n in range(len(cells))]
for no_cell in range(len(cells)):
    cell_times = mat_data[cells[no_cell]]['times']
    for no_inputset in range(len(inputsets_names)):
        for no_train in range(trains):
            datasets[no_cell][no_inputset][no_train] = (inputsets[no_inputset][0][no_train])
        for no_repetition in range(repetitions):
            for no_train in range(trains):
                dataset_index = (trains + no_repetition * trains + no_train)
                idx = (no_inputset * repetitions * trains + no_repetition * trains + no_train)
                train_start = (mat_data[stim_single_train_start]['times'][idx])
                datasets[no_cell][no_inputset][dataset_index] = [spike for spike in cell_times if train_start <= spike < train_start + train_length]
                datasets[no_cell][no_inputset][dataset_index] = [spike - train_start for spike in datasets[no_cell][no_inputset][dataset_index]]              
           
# plotting datasets and calculating correlation coefficients
mean_corrcoef = [ [[] for i in range(len(inputsets_names))] for i in range(len(cells_names))]
for no_cell in range(len(cells_names)):
    for no_inputset in range(len(inputsets_names)):
        plot_datasets_raster(datasets[no_cell][no_inputset],output_folder,'dataset cell ' + str(no_cell+1) + ' ' + inputsets_names[no_inputset], bin_width)
        mean_corrcoef[no_cell][no_inputset] = plot_datasets_matrix(datasets[no_cell][no_inputset],output_folder,'dataset cell ' + str(no_cell+1) + ' ' + inputsets_names[no_inputset], bin_width)
mean_corrcoef = pd.DataFrame(mean_corrcoef,index=cells_names,columns=inputsets_names)
inputset_corr_df = pd.DataFrame([inputset_corr],index=['inputsets'],columns=inputsets_names)
mean_corrcoef = pd.concat([inputset_corr_df, mean_corrcoef])

# saving results
save_results(mean_corrcoef)