import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
import shutil

sns.set(style='whitegrid')

EXCEL_PATH = 'پروژه 3.xlsx'

def normalize_size(val):
    """Convert a size token like '700KB' or '700 KB' or numeric to integer KB."""
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        return int(val)
    s = str(val)
    # extract first number
    m = re.search(r"(\d+)", s)
    if not m:
        return None
    return int(m.group(1))


def detect_columns(df):
    # Assume first non-numeric-like column is the size/index
    # Find numeric columns (most values coercible to numeric)
    numeric_counts = {}
    for col in df.columns:
        numeric_series = pd.to_numeric(df[col].astype(str).str.replace('[^0-9.-]', '', regex=True), errors='coerce')
        numeric_counts[col] = numeric_series.notna().sum()
    # pick the column with smallest numeric_count as size (usually)
    size_col = min(numeric_counts, key=lambda c: numeric_counts[c])
    alg_cols = [c for c in df.columns if c != size_col]
    return size_col, alg_cols


def read_and_prepare(path=EXCEL_PATH):
    df = pd.read_excel(path, sheet_name=0)
    size_col, alg_cols = detect_columns(df)
    df = df.rename(columns={size_col: 'Size'})
    df['Size_KB'] = df['Size'].apply(normalize_size)
    for c in alg_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    return df, alg_cols


def plot_figures(df, alg_cols, prefix=''):
    # Bar chart: comparing algorithms per size
    plt.figure(figsize=(8, 5))
    df_m = df.melt(id_vars=['Size_KB'], value_vars=alg_cols, var_name='Alg', value_name='Value')
    sns.barplot(data=df_m, x='Size_KB', y='Value', hue='Alg')
    plt.title('Bar chart: Algorithms vs Size (KB)')
    plt.tight_layout()
    fname = f'{prefix}bar_chart.png'
    plt.savefig(fname, dpi=150)
    plt.close()

    # Line chart
    plt.figure(figsize=(8, 5))
    for c in alg_cols:
        plt.plot(df['Size_KB'], df[c], marker='o', label=c)
    plt.legend()
    plt.title('Line chart: Performance trends')
    plt.xlabel('Size (KB)')
    plt.tight_layout()
    fname = f'{prefix}line_chart.png'
    plt.savefig(fname, dpi=150)
    plt.close()

    # Box plot
    plt.figure(figsize=(8, 5))
    sns.boxplot(data=df[alg_cols])
    plt.title('Box plot: Algorithm distributions')
    plt.tight_layout()
    fname = f'{prefix}box_plot.png'
    plt.savefig(fname, dpi=150)
    plt.close()

    print(f'Saved plots: {prefix}bar_chart.png, {prefix}line_chart.png, {prefix}box_plot.png')


def append_row(path=EXCEL_PATH, size_value='700KB', alg_values=None):
    if alg_values is None:
        alg_values = [80, 320, 700]
    # read original and backup it first
    df = pd.read_excel(path, sheet_name=0)
    backup = path + '.xlsx.bak'
    shutil.copy2(path, backup)
    size_col, alg_cols = detect_columns(df)
    new_row = {size_col: size_value}
    for c, v in zip(alg_cols, alg_values):
        new_row[c] = v
    new_df = pd.concat([df, pd.DataFrame([new_row], columns=df.columns)], ignore_index=True)
    new_df.to_excel(path, index=False)
    print(f'Appended row and saved to {path} (backup: {backup})')


if __name__ == '__main__':
    df, alg_cols = read_and_prepare()
    print('Detected algorithm columns:', alg_cols)
    plot_figures(df, alg_cols, prefix='before_')

    # Append new row (700KB, 80, 320, 700)
    append_row(size_value='700KB', alg_values=[80, 320, 700])

    # Reread and replot
    df2, alg_cols2 = read_and_prepare()
    plot_figures(df2, alg_cols2, prefix='after_')

    if len(alg_cols2) >= 2:
        alg2 = alg_cols2[1]
        df_filtered = df2[df2['Size_KB'].between(100, 600)]
        mean_alg2 = df_filtered[alg2].mean()
        print(f'Mean of {alg2} for sizes 100KB-600KB: {mean_alg2}')
    else:
        print('Could not find Alg.2 column automatically.')
