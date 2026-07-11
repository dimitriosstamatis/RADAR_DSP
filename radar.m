%% Load and prepare data
% Load raw data into 'raw' variable.
gesture_name = 'closing-hand';
load(strcat('m_data/', gesture_name, '.mat'));

% n_frames = 40;
% n_chirps = 32;
% n_samples = 32;
% n_channels = 3;
[n_frames, n_chirps, n_samples, n_channels] = size(raw);

% Use only one of the channels.
raw = raw(:,:,:,3);

%% TODO: Calculate range-Doppler matrices

chirp_sum = sum(raw, 3);
raw = raw - (chirp_sum / n_samples);

hann_window(1, 1, :) = hann(n_samples);
raw = raw .* hann_window;

fft_1 = fft(raw, [], 3);
fft_1 = fft_1(:, :, 1:n_samples/2);

fft_2 = fft(fft_1, [], 2);

result_fft_2 = fftshift(abs(fft_2), 2);

% range-Doppler matrices
rdm = result_fft_2;


%% Visualization
writerObj = VideoWriter(strcat(gesture_name, '.avi'));
writerObj.FrameRate = 10;
open(writerObj);

[~,c] = contourf(1:n_samples/2, -n_chirps/2:n_chirps/2-1, log10(squeeze(rdm(1,:,:))));
title('Range-Doppler')
xlabel('Range bins')
ylabel('Velocity bins')
for i = 1:n_frames
    set(c, 'ZData', log10(squeeze(rdm(i,:,:))))
    pause(0.1)
    
    writeVideo(writerObj, getframe(gcf));
end

close(writerObj);

%% TODO: Implement Fast-Furier-Transformation
function X = my_fft(x, dim)
if nargin < 2
    dim = find(size(x) > 1, 1);
    if isempty(dim), dim = 1; end
end

perm = 1:max(ndims(x), dim);
perm([1 dim]) = perm([dim 1]);
xp = permute(x, perm);
sz = size(xp);
xp = reshape(xp, size(xp,1), []);

Xp = fft_cols(xp);

Xp = reshape(Xp, sz);
X  = ipermute(Xp, perm);
end

function X = fft_cols(x)
N = size(x, 1);
if N == 1
    X = x;
    return;
end
if mod(N, 2) ~= 0
    n = 0:N-1;
    X = exp(-1j*2*pi*(n.')*n/N) * x;
    return;
end
even = fft_cols(x(1:2:end, :));
odd  = fft_cols(x(2:2:end, :));
k  = (0:N/2-1).';
tw = exp(-1j*2*pi*k/N) .* odd;
X  = [even + tw; even - tw];
end