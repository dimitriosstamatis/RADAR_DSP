# Generated with the AI assistant Claude (Anthropic).
# Repeats the processing steps of radar.m in Python and creates the figures and GIFs in figures/.
# Usage: python radar_figures.py m_data figures

import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import scipy.io
import scipy.signal
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else 'm_data'
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else 'figures'

GESTURES = [
    ('horizontal-swipe-left-right', 'Swipe left to right'),
    ('horizontal-swipe-right-left', 'Swipe right to left'),
    ('vertical-swipe-up', 'Swipe up'),
    ('vertical-swipe-down', 'Swipe down'),
    ('virtual-slider-up', 'Virtual slider up'),
    ('virtual-slider-down', 'Virtual slider down'),
    ('closing-hand', 'Closing hand'),
]

# from m_data/settings.txt
RANGE_RES = 0.035
SPEED_RES = 0.0680625
FRAME_RATE = 28.3

DB_RANGE = 30
CM = 1 / 2.54
YELLOW_RED = LinearSegmentedColormap.from_list('yellow_red', ['#FFFF00', '#FF0000'])

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['XCharter', 'Charter', 'Bitstream Charter', 'DejaVu Serif'],
    'font.size': 10,
    'savefig.bbox': 'tight',
})


# same chain as radar.m: channel 3, chirp mean removal, Hann window, range FFT, Doppler FFT
def range_doppler(name):
    raw = scipy.io.loadmat(os.path.join(DATA_DIR, name + '.mat'))['raw']
    n_samples = raw.shape[2]
    raw = raw[:, :, :, 2].astype(float)
    raw = raw - raw.mean(axis=2, keepdims=True)
    raw = raw * scipy.signal.windows.hann(n_samples, sym=True)
    fft_1 = np.fft.fft(raw, axis=2)[:, :, :n_samples // 2]
    fft_2 = np.fft.fft(fft_1, axis=1)
    return np.abs(np.fft.fftshift(fft_2, axes=1))


# frame with the most energy away from zero velocity
def busiest_frame(rdm):
    n_chirps = rdm.shape[1]
    moving = np.abs(np.arange(n_chirps) - n_chirps // 2) >= 2
    return int(np.argmax((rdm[:, moving, :] ** 2).sum(axis=(1, 2))))


# grid of seven panels and a colorbar in the eighth cell
def panel_grid():
    fig, axes = plt.subplots(2, 4, figsize=(17 * CM, 9 * CM), sharex=True, sharey=True)
    axes[0, 3].tick_params(labelbottom=True)
    axes[1, 3].axis('off')
    return fig, axes


# colorbar, axis labels and file output
def finish(fig, axes, contours, xlabel, cbar_label, name):
    for ax in [axes[1, 0], axes[1, 1], axes[1, 2], axes[0, 3]]:
        ax.set_xlabel(xlabel)
    for ax in axes[:, 0]:
        ax.set_ylabel('Velocity [m/s]')
    cax = axes[1, 3].inset_axes([0.08, 0.0, 0.08, 1.0])
    cbar = fig.colorbar(contours, cax=cax)
    cbar.set_label(cbar_label)
    fig.tight_layout(h_pad=0.6, w_pad=0.4)
    fig.savefig(os.path.join(OUT_DIR, name + '.png'), dpi=200)
    plt.close(fig)


# animated range-Doppler map of one gesture, all frames, 10 frames per second
def make_gif(name, ranges, speeds, times, levels):
    rdm = range_doppler(name)
    db = np.clip(20 * np.log10(rdm / rdm.max()), -DB_RANGE, 0)
    fig, ax = plt.subplots(figsize=(9 * CM, 6.5 * CM))
    contours = ax.contourf(ranges, speeds, db[0], levels=levels, cmap=YELLOW_RED)
    cbar = fig.colorbar(contours, ax=ax)
    cbar.set_label('Magnitude [dB]')
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Velocity [m/s]')
    fig.tight_layout()
    images = []
    for frame in range(len(times)):
        contours.remove()
        contours = ax.contourf(ranges, speeds, db[frame], levels=levels, cmap=YELLOW_RED)
        ax.set_title(f't = {times[frame]:.2f} s', fontsize=9, loc='left')
        fig.canvas.draw()
        image = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3])
        images.append(image.convert('P', palette=Image.ADAPTIVE, colors=64))
    plt.close(fig)
    images[0].save(os.path.join(OUT_DIR, name + '.gif'), save_all=True,
                   append_images=images[1:], duration=100, loop=0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    levels = np.linspace(-DB_RANGE, 0, 11)
    rdm = range_doppler(GESTURES[0][0])
    n_frames, n_chirps, n_bins = rdm.shape
    ranges = np.arange(n_bins) * RANGE_RES
    speeds = (np.arange(n_chirps) - n_chirps // 2) * SPEED_RES
    times = np.arange(n_frames) / FRAME_RATE

    fig_rd, axes_rd = panel_grid()
    fig_vt, axes_vt = panel_grid()
    for i, (name, label) in enumerate(GESTURES):
        rdm = range_doppler(name)

        frame = busiest_frame(rdm)
        db = 20 * np.log10(rdm[frame] / rdm[frame].max())
        ax = axes_rd.flat[i]
        contours_rd = ax.contourf(ranges, speeds, np.clip(db, -DB_RANGE, 0), levels=levels,
                                  cmap=YELLOW_RED)
        ax.set_title(label, fontsize=9)
        print(f'{name}: frame {frame + 1}')

        power = (rdm ** 2).sum(axis=2)
        db = 10 * np.log10(power / power.max())
        ax = axes_vt.flat[i]
        contours_vt = ax.contourf(times, speeds, np.clip(db, -DB_RANGE, 0).T, levels=levels,
                                  cmap=YELLOW_RED)
        ax.set_title(label, fontsize=9)

    finish(fig_rd, axes_rd, contours_rd, 'Range [m]', 'Magnitude [dB]', 'range_doppler_overview')
    finish(fig_vt, axes_vt, contours_vt, 'Time [s]', 'Power [dB]', 'velocity_over_time')

    for name, label in GESTURES:
        make_gif(name, ranges, speeds, times, levels)


if __name__ == '__main__':
    main()
